#!/usr/bin/env python3
"""Run the skill evals, save all the data, and compare with the last fair run.

Read evals/METHODOLOGY.md first. It says what must stay fixed between runs.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from store import ROOT, case_identity, load_runs, save_run

# Change the pinned models deliberately: a new model also moves the scores.
MODEL = "claude-opus-5-6"
JUDGE = "claude-opus-5-6"
# These options change how a run behaves. They are saved with each run.
SETTINGS = ["--scaffold", "--ablation", "with-without"]
SETTINGS += ["--allow-tools", "Bash", "Write", "Edit", "--threshold", "0", "-j", "5"]
INPUT_LIMIT = 2000


def git(*args: str) -> str:
    command = ["git", "-C", str(ROOT), *args]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def patched_copy(patch: Path, target: Path) -> Path:
    """Copy the plugin and apply a candidate change, so the repository stays clean."""
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for name in filter(None, names.split("\0")):
        source = ROOT / name
        if source.is_file() or source.is_symlink():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target / name, follow_symlinks=False)
    command = ["git", "apply", "--verbose", str(patch.resolve())]
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(target.parent)}
    subprocess.run(command, cwd=target, env=env, check=True)
    return target


def read_trace(path: Path, scrub) -> dict:
    """Keep the final answer, the tool calls, and the files the model wrote."""
    answer, tools, files = None, [], {}
    for line in path.read_text(errors="replace").splitlines():
        record = json.loads(line)
        if record.get("type") == "result":
            answer = scrub(record.get("result") or "")
        if record.get("type") != "assistant":
            continue
        for block in record["message"]["content"]:
            if block.get("type") != "tool_use":
                continue
            data = dict(block["input"])
            if block["name"] == "Write":
                files[scrub(data["file_path"])] = scrub(data.pop("content", ""))
            text = scrub(json.dumps(data, ensure_ascii=False))
            tools.append({"name": block["name"], "input": text[:INPUT_LIMIT]})
    return {"answer": answer, "tools": tools, "files": files}


def compact_run(run: dict, scrub) -> dict:
    trace = Path(run["tracePath"]) if run.get("tracePath") else None
    saved = {"answer": None, "tools": None, "files": {}}
    if trace and trace.exists():
        saved = read_trace(trace, scrub)
    graders = {}
    for grader in run["graders"]:
        item = {"passed": grader["passed"], "scored": grader["scored"]}
        item["why"] = scrub(grader.get("explanation") or "")
        if grader.get("judgeVotes"):
            item["votes"] = grader["judgeVotes"]
        evidence = scrub(grader.get("evidence") or "")
        saved["answer"] = saved["answer"] or evidence or None
        if evidence and evidence != saved["answer"]:
            item["evidence"] = evidence
        graders[grader["name"]] = item
    return {
        "score": run["score"],
        "turns": run["turns"],
        "cost_usd": round(run["costUsd"], 4),
        "seconds": run["durationSeconds"],
        "error": run.get("error"),
        "graders": graders,
        **saved,
    }


def remove_kept(result: dict) -> None:
    """Delete the temporary run folders, which the CLI seals with mode 000."""
    for case in result["cases"]:
        for run in [r for runs in case["arms"].values() for r in runs or []]:
            folder = Path(run.get("tracePath") or "/").parent.parent
            if re.fullmatch(r"(/private)?/tmp/e-\w+", str(folder)):
                subprocess.run(["chmod", "-R", "u+rwx", str(folder)], check=False)
                shutil.rmtree(folder, ignore_errors=True)


def summarize(result: dict, args: argparse.Namespace, root: Path) -> dict:
    def scrub(text: str) -> str:
        """Remove local paths: the saved runs go into a public repository."""
        text = re.sub(r"(/private)?/tmp/e-\w+/home/cwd", "<cwd>", text)
        text = re.sub(r"(/private)?/tmp/e-\w+", "<run>", text)
        for path in {str(root), str(root.resolve()), str(ROOT)}:
            text = text.replace(path, "<plugin>")
        return text.replace(str(Path.home()), "~")

    cases = {}
    for case in result["cases"]:
        cases[case["name"]] = {
            **case_identity(root, case["name"]),
            "with": case["aggregates"].get("score"),
            "without": case["aggregates"].get("scoreWithout"),
            "weights": {g["name"]: g["weight"] for g in case["graders"]},
            "arms": {
                arm: [compact_run(run, scrub) for run in runs or []]
                for arm, runs in case["arms"].items()
            },
        }
    started = datetime.fromisoformat(result["startedAt"])
    name = started.astimezone().strftime("%Y-%m-%d-%H%M")
    patch = args.patch and {"name": args.patch.name, "text": args.patch.read_text()}
    return {
        "schema": 1,
        "id": f"{name}-{args.label}" if args.label else name,
        "started_at": result["startedAt"],
        "label": args.label,
        "note": args.note,
        "patch": patch,
        "plugin": result["suite"]["plugins"][0]["version"],
        "commit": git("describe", "--always", "--dirty").strip(),
        "cli": result["claudeVersion"],
        "model": args.model,
        "judge": args.judge,
        "settings": " ".join(SETTINGS),
        "platform": f"{platform.system()} {platform.machine()}",
        "runs": args.runs,
        "cost_usd": round(result["costUsd"], 2),
        "seconds": result["durationSeconds"],
        "partial": result["partial"],
        "cases": cases,
    }


def previous(name: str, entry: dict) -> dict | None:
    """Return the newest fair result: same case files, models and settings."""
    for run in reversed(load_runs()):
        fixed = all(run[key] == entry[key] for key in ("model", "judge", "settings"))
        case = run["cases"].get(name)
        if not fixed or not case or run["patch"] or run["id"] == entry["id"]:
            continue
        if case["case_sha"] == entry["cases"][name]["case_sha"]:
            return case
    return None


def fmt(value: float | None) -> str:
    return "  -  " if value is None else f"{value:5.2f}"


def print_table(entry: dict) -> None:
    print(f"\n{'case':22} {'skill':>5} {'none':>5} {'last':>5}  graders that failed")
    for name, case in entry["cases"].items():
        runs = case["arms"].get("with", [])
        failed = []
        for grader in case["weights"]:
            marks = [r["graders"][grader]["passed"] for r in runs if r["graders"]]
            if not all(marks):
                failed.append(f"{grader} {marks.count(False)}/{len(marks)}")
        errors = sum(1 for run in runs if run["error"])
        old = previous(name, entry)
        print(
            f"{name:22} {fmt(case['with'])} {fmt(case['without'])} "
            f"{fmt(old['with'] if old else None)}  {', '.join(failed)}"
            f"{f' [{errors} run errors]' if errors else ''}"
        )
    print(f"\nmodel {entry['model']}, {entry['runs']} runs, ${entry['cost_usd']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", help="run only the cases with this tag")
    parser.add_argument("--case", help="run only the cases that match this glob")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--patch", type=Path, help="test a change on a copy")
    parser.add_argument("--label", help="short name, added to the run id")
    parser.add_argument("--note", help="one sentence: why you made this run")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--judge", default=JUDGE)
    parser.add_argument("--max-cost", type=float, default=40)
    parser.add_argument("--keep", action="store_true", help="keep the run folders")
    parser.add_argument("--save", action="store_true", help="save to evals/runs")
    args = parser.parse_args()
    if args.label and not re.fullmatch(r"[\w.-]+", args.label):
        parser.error("--label: use only letters, digits, '.', '_' and '-'")

    out = Path(tempfile.mkdtemp(prefix="skill-evals-"))
    root = patched_copy(args.patch, out / "plugin") if args.patch else ROOT
    command = ["claude", "plugin", "eval", str(root), "--trust-plugin"]
    command += ["--no-publish", "--keep-temp", *SETTINGS]
    command += ["--runs", str(args.runs), "--model", args.model]
    command += ["--judge-model", args.judge, "--max-cost-usd", str(args.max_cost)]
    command += ["--output-dir", str(out), "--json", str(out / "result.json")]
    if args.skill:
        command += ["--tag", args.skill]
    if args.case:
        command += ["--case", args.case]
    # Without the key, the CLI uses the signed-in subscription.
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    log = out / "eval.log"
    with log.open("w") as handle:
        code = subprocess.run(command, env=env, stderr=handle, check=False).returncode
    if not (out / "result.json").exists():
        print(log.read_text()[-3000:], file=sys.stderr)
        print("The eval wrote no result.", file=sys.stderr)
        return code or 1

    result = json.loads((out / "result.json").read_text())
    if code != 0 or result["partial"] or not result["cases"]:
        print(f"The eval did not complete (exit {code}). See {log}", file=sys.stderr)
        code = code or 1
    entry = summarize(result, args, root)
    print_table(entry)
    if args.save and code == 0:
        print(f"saved {save_run(entry)}")
    if args.keep:
        print(f"kept {out}")
    elif code == 0:
        remove_kept(result)
        shutil.rmtree(out, ignore_errors=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
