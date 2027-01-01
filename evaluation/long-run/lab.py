"""Paired long-run experiments. Planning is offline. Live calls require --live."""

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
import random
import subprocess
import time
from pathlib import Path
from cases import SKILL, BRIEFS, intake, assess
from runtimes import BINS, invoke
import workload

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    temp.replace(path)


def digest():
    files = [
        *(ROOT / name for name in ("lab.py", "cases.py", "runtimes.py", "workload.py")),
        SKILL / "SKILL.md",
        *SKILL.glob("assets/*"),
        *SKILL.glob("references/*"),
        SKILL / "scripts/render.py",
    ]
    return hashlib.sha256(
        b"\0".join(p.read_bytes() for p in sorted(files) if p.is_file())
    ).hexdigest()


def version(host):
    p = subprocess.run(
        [BINS[host], "--version"],
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    return (p.stdout or p.stderr).strip().splitlines()[0]


def schedule(cases, hosts, reps, seed):
    rng = random.Random(seed)
    first = {(h, c): rng.randrange(2) for h in hosts for c in cases}
    rows = []
    for rep in range(reps):
        order = list(cases)
        rng.shuffle(order)
        for case in order:
            for h in hosts:
                arms = ["raw", "skill"]
                if (first[h, case] + rep) % 2:
                    arms.reverse()
                for arm in arms:
                    rows.append(
                        dict(
                            id=f"{h}-{case}-{rep:03}-{arm}",
                            host=h,
                            case=case,
                            rep=rep,
                            arm=arm,
                            seed=seed + rep,
                            day=[20, 18, 21, 22, 19][rep % 5],
                        )
                    )
    return rows


def make_prompt(row):
    case, arm = row["case"], row["arm"]
    if case == "reports":
        return workload.prompt(arm, workload.SPECS, row["day"])
    return intake(case, arm, "Hermes" if row["host"] == "hermes" else "plain")


def grade(row, answer):
    if row["case"] == "reports":
        return workload.score(answer, workload.SPECS, row["seed"], row["day"])
    return assess(row["case"], answer)


def run_host(folder, manifest, host, deadline):
    for row in manifest["trials"]:
        if row["host"] != host:
            continue
        path = folder / (row["id"] + ".json")
        if path.exists():
            if json.loads(path.read_text())["status"] != "ok":
                break
            continue
        remaining = int(deadline - time.monotonic())
        if remaining < 5:
            break
        if digest() != manifest["digest"]:
            raise RuntimeError("skill or lab changed during run")
        prompt = (folder / (row["id"] + ".txt")).read_text()
        if hashlib.sha256(prompt.encode()).hexdigest() != row["prompt_sha256"]:
            raise RuntimeError("prompt changed")
        # Reserve before the call. An interrupted trial must never be auto-replayed.
        with path.open("x") as f:
            json.dump(dict(status="interrupted"), f)
        data = invoke(
            host,
            prompt,
            min(remaining, manifest["timeout"]),
            manifest["models"].get(host),
        )
        if data["status"] == "ok":
            data["grade"] = grade(row, data["answer"])
        save(path, data)
        print(
            row["id"],
            data["status"],
            data["seconds"],
            data.get("grade", data.get("signals")),
            flush=True,
        )
        if data["status"] != "ok":
            break


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cases",
        nargs="+",
        choices=[*BRIEFS, "reports"],
        default=["ambiguous", "reports"],
    )
    parser.add_argument("--hosts", nargs="+", choices=list(BINS), default=list(BINS))
    parser.add_argument("--reps", type=int, default=1)
    parser.add_argument("--seed", type=int, default=813)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument(
        "--wall", type=int, default=900, help="seconds per invocation across all hosts"
    )
    parser.add_argument("--max-calls", type=int, default=16)
    parser.add_argument("--model", action="append", default=[], metavar="HOST=MODEL")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    if (
        min(args.timeout, args.wall) < 5
        or not 1 <= args.reps <= 500
        or len(set(args.hosts)) != len(args.hosts)
        or len(set(args.cases)) != len(args.cases)
    ):
        parser.error("invalid limits or repeated case/host")
    if args.resume:
        folder = args.resume.resolve()
        manifest = json.loads((folder / "manifest.json").read_text())
        if manifest["digest"] != digest():
            parser.error("skill or lab changed. Start a fresh block.")
    else:
        if any("=" not in m or not m.split("=", 1)[1].strip() for m in args.model):
            parser.error("use --model HOST=MODEL")
        models = dict(m.split("=", 1) for m in args.model)
        if not models.keys() <= set(args.hosts):
            parser.error("unknown host in model override")
        rows = schedule(args.cases, args.hosts, args.reps, args.seed)
        manifest = dict(
            seed=args.seed,
            digest=digest(),
            models=models,
            timeout=args.timeout,
            trials=rows,
            versions={h: version(h) for h in args.hosts},
        )
        folder = RUNS / datetime.datetime.now(datetime.UTC).strftime(
            "%Y%m%dT%H%M%S.%fZ"
        )
    hosts = list(manifest["versions"])
    total = len(manifest["trials"])
    print(
        f"{total} planned calls. Overall time limit this invocation {args.wall}s. {folder}",
        flush=True,
    )
    if total > args.max_calls:
        parser.error("increase --max-calls explicitly to cover this design")
    if not args.resume:
        folder.mkdir(parents=True)
        cache = {}
        for row in manifest["trials"]:
            key = (row["case"], row["arm"], row["day"], row["host"] == "hermes")
            if key not in cache:
                cache[key] = make_prompt(row)
            prompt = cache[key]
            row["prompt_sha256"] = hashlib.sha256(prompt.encode()).hexdigest()
            (folder / (row["id"] + ".txt")).write_text(prompt)
        save(folder / "manifest.json", manifest)
    if not args.live:
        print("Offline plan. Pass --live --resume", folder, "to execute.")
        return
    if any(version(h) != manifest["versions"][h] for h in hosts):
        parser.error("CLI version drift")
    deadline = time.monotonic() + args.wall
    with concurrent.futures.ThreadPoolExecutor(len(hosts)) as pool:
        jobs = [pool.submit(run_host, folder, manifest, h, deadline) for h in hosts]
        for job in jobs:
            job.result()
    from report import report

    report(folder)
    if any(
        not (p := folder / (r["id"] + ".json")).exists()
        or json.loads(p.read_text())["status"] != "ok"
        for r in manifest["trials"]
    ):
        raise SystemExit("Incomplete block. Inspect the missing or failed trials.")


if __name__ == "__main__":
    main()
