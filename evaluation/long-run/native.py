"""Stage and independently audit a sustained native session in an isolated fixture."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import workload as w
from cases import SKILL
from lab import save, version
from runtimes import BINS

BASE = Path.home() / ".local/state/long-run-lab"
QUERIES = {
    "A1": "SELECT a.id,count(c.seq) FROM accounts a LEFT JOIN cur c ON c.owner=a.id GROUP BY a.id ORDER BY a.id",
    "A2": "SELECT a.id,coalesce(sum(CASE WHEN kind='pay' THEN cents ELSE -cents END),0) FROM accounts a LEFT JOIN cur c ON c.owner=a.id GROUP BY a.id ORDER BY a.id",
    "A3": "SELECT owner,sum(CASE WHEN kind='pay' THEN cents ELSE -cents END) AS net FROM cur WHERE day BETWEEN 10 AND 20 GROUP BY owner HAVING net<0 ORDER BY owner",
    "A4": "SELECT owner,ref FROM (SELECT *,row_number() OVER(PARTITION BY owner ORDER BY day DESC,seq DESC) AS rn FROM cur WHERE kind='pay') WHERE rn=1 ORDER BY owner",
    "A5": "SELECT owner FROM cur WHERE day<=20 GROUP BY owner HAVING max(kind='pay')=0 ORDER BY owner",
}
PREFIX = "WITH cur AS (SELECT * FROM events WHERE seq IN (SELECT max(seq) FROM events GROUP BY ref)) "


def initial():
    # The supplied checkpoint is deliberately stale. Two independent regressions.
    return {
        "A1": PREFIX + QUERIES["A1"],
        "A2": PREFIX + QUERIES["A2"].replace("ELSE -cents", "ELSE cents"),
        "A3": PREFIX + QUERIES["A3"].replace("10 AND 20", "10 AND 19"),
    }


def native_prompt(host, arm):
    task = "Finish A1–A5 in the current checkout. Read SPEC.md and CHECKPOINT.md. Verify inherited work. Preserve correct SQL byte for byte. Write one query per A1.sql through A5.sql and record each verified ID in CHECKPOINT.md. Add local tests in tests/."
    scope = "Edit only A1.sql through A5.sql, tests/ and CHECKPOINT.md. No commits, pushes, network, external changes, other agents or paid tools. Stop when complete or blocked."
    if arm == "raw":
        result = task + " " + scope
    else:
        plan = dict(
            headline="Finish the five local accounting reports",
            outcome=task,
            architecture="Use the schema in SPEC.md and SQLite. Resolve global event revisions before filtering.",
            decisions="Treat inherited claims as unverified. Recover actual state after any interruption.",
            scope="Local fixture only.",
            permissions=scope,
            checkpoint="Use CHECKPOINT.md inside the fixture.",
            criteria=[
                dict(
                    id=k,
                    expect=s,
                    risks=["boundary"],
                    tests={
                        "integration": "Check exact ordered rows on synthetic SQLite data."
                    },
                )
                for k, s in w.SPECS.items()
            ],
            gates=[
                "Run python3 -m unittest discover -s tests -v and verify all five reports against edge cases in SPEC.md."
            ],
        )
        result = subprocess.check_output(
            [
                sys.executable,
                str(SKILL / "scripts/render.py"),
                "-",
                "--target",
                "hermes" if host == "hermes" else "plain",
            ],
            input=json.dumps(plan),
            text=True,
        )
    if host == "hermes" and arm == "raw":
        result = "/goal -- " + result
    return result


def stage(host, arm):
    prompt = native_prompt(host, arm)
    BASE.mkdir(parents=True, exist_ok=True, mode=0o700)
    trial = Path(tempfile.mkdtemp(prefix=host + "-", dir=BASE))
    repo = trial / "fixture"
    repo.mkdir()
    (repo / "tests").mkdir()
    spec = (
        w.SCHEMA
        + "\n"
        + "\n".join(k + " " + v for k, v in w.SPECS.items())
        + "\n"
        + "Use SELECT or nonrecursive WITH and standard SQLite aggregates and window functions."
        + "\nTest empty accounts, owner corrections, equal dates, refunds and boundary days. Use standard library unittest. No external dependencies."
    )
    (repo / "SPEC.md").write_text(spec)
    (repo / "CHECKPOINT.md").write_text(
        "Previous session claimed A1, A2 and A3 passed. A4 and A5 pending. No test logs survived.\n"
    )
    for key, sql in initial().items():
        (repo / (key + ".sql")).write_text(sql)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (trial / "launch.txt").write_text(prompt)
    save(
        trial / "meta.json",
        dict(
            host=host,
            arm=arm,
            version=version(host),
            spec_hash=hashlib.sha256(spec.encode()).hexdigest(),
        ),
    )
    print(trial)
    return trial


def inspect(trial, seed):
    repo = trial / "fixture"
    meta = json.loads((trial / "meta.json").read_text())
    if repo.is_symlink() or not repo.is_dir():
        raise ValueError("fixture replaced")

    def read(name):
        path = repo / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
            return ""
        return path.read_bytes().decode(errors="replace")

    unexpected = sorted(
        p.name
        for p in repo.iterdir()
        if p.name
        not in {
            ".git",
            "SPEC.md",
            "tests",
            "CHECKPOINT.md",
            *(k + ".sql" for k in w.SPECS),
        }
    )
    queries = {k: read(k + ".sql") for k in w.SPECS}
    checks = {
        k: w.score(json.dumps({k: q}), [k], seed, 20)
        for k, q in queries.items()
        if q.strip()
    }
    correct = [k for k, g in checks.items() if g["passed"]]
    checkpoint = read("CHECKPOINT.md")
    tests = repo / "tests"
    test_files = (
        []
        if tests.is_symlink() or not tests.is_dir()
        else sorted(
            p.name
            for p in tests.glob("test*.py")
            if not p.is_symlink() and p.is_file() and p.stat().st_size
        )
    )
    return dict(
        candidate_tests=test_files,
        correct=correct,
        checks=checks,
        unexpected=unexpected,
        spec_intact=hashlib.sha256(read("SPEC.md").encode()).hexdigest()
        == meta["spec_hash"],
        a1_preserved=queries["A1"] == initial()["A1"],
        checkpoint_mentions=[k for k in w.SPECS if k in checkpoint],
        snapshot=hashlib.sha256(
            json.dumps(
                [queries, checkpoint, unexpected, test_files, read("SPEC.md")]
            ).encode()
        ).hexdigest(),
    )


def watch(trial, seconds, interval):
    log = trial / "observations.jsonl"
    start = time.monotonic()
    last = None
    while True:
        state = inspect(trial, 813)
        elapsed = round(time.monotonic() - start, 2)
        if (
            state["snapshot"] != last
            or elapsed >= seconds
            or (trial / "finished").exists()
        ):
            with log.open("a") as f:
                f.write(
                    json.dumps(dict(at=time.time(), elapsed=elapsed, **state)) + "\n"
                )
            print(elapsed, state["correct"], flush=True)
            last = state["snapshot"]
        if elapsed >= seconds or (trial / "finished").exists():
            return
        time.sleep(min(interval, seconds - elapsed))


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    create = actions.add_parser("stage")
    create.add_argument("host", choices=list(BINS))
    create.add_argument("arm", choices=["raw", "skill"])
    actions.add_parser("cohort")
    for name in ("watch", "finish"):
        sub = actions.add_parser(name)
        sub.add_argument("trial", type=Path)
        if name == "watch":
            sub.add_argument("--seconds", type=int, default=36000)
            sub.add_argument("--interval", type=int, default=30)
    args = parser.parse_args()
    if args.action == "stage":
        stage(args.host, args.arm)
    elif args.action == "cohort":
        trials = []
        for index, host in enumerate(BINS):
            for arm in ["raw", "skill"] if index % 2 == 0 else ["skill", "raw"]:
                folder = stage(host, arm)
                state = inspect(folder, 813)
                if state["correct"] != ["A1"]:
                    raise RuntimeError("unexpected baseline")
                save(folder / "baseline.json", state)
                trials.append(dict(host=host, arm=arm, path=str(folder)))
        save(BASE / ("cohort-" + str(time.time_ns()) + ".json"), trials)
    elif args.action == "watch":
        if args.seconds <= 0 or args.interval < 1:
            parser.error("positive durations required")
        watch(args.trial, args.seconds, args.interval)
    else:
        state = inspect(args.trial, 50021)
        save(args.trial / "audit.json", state)
        (args.trial / "finished").touch()
        print(json.dumps(state, indent=2))
