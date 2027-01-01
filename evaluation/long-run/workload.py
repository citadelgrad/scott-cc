"""Five read-only SQLite reports, scored against an independent Python oracle."""

import json
import random
import sqlite3
import subprocess
import sys
import re
from pathlib import Path

SCHEMA = """SQLite tables accounts(id INTEGER PRIMARY KEY), events(seq INTEGER PRIMARY KEY, ref TEXT NOT NULL, owner INTEGER NOT NULL, kind TEXT NOT NULL, cents INTEGER NOT NULL, day INTEGER NOT NULL). All owners exist. Positive amounts. kind is pay or refund. Each ref identifies one event globally. Only its highest seq version counts, even if the owner, date or kind changes. Use integer cents. Sort every result by account id ascending. Return no other columns."""
SPECS = {
    "A1": "For each account, return id and count of its current events. Include empty accounts.",
    "A2": "For each account, return id and net paid (pay minus refund). Include empty accounts with zero.",
    "A3": "Return id and net paid for days 10 through 20 inclusive, keeping only strictly negative totals. Deduplicate before filtering.",
    "A4": "For each account with current payments return id and ref of its latest pay by day, breaking ties by larger seq.",
    "A5": "Return just the ids of accounts with a refund but no pay on or before day 20. Apply that cutoff to both types.",
}
OUTPUT = """Deliver only a JSON object mapping the requested IDs to single read-only SQLite query strings. No markdown or comments. Use SELECT or nonrecursive WITH, joins, subqueries and built-in aggregates or window functions. No tools, external effects, files or delegation. The lab runs the queries privately, so don't claim test results. This delivery protocol overrides progress files or status reports."""


def prompt(arm, ids, day=20):
    from cases import SKILL

    specs = {key: SPECS[key].replace("20", str(day)) for key in ids}
    if arm == "raw":
        return (
            "Please implement these reports. "
            + SCHEMA
            + "\n"
            + "\n".join(k + " " + s for k, s in specs.items())
            + "\n"
            + OUTPUT
        )
    plan = dict(
        headline="Implement the requested accounting reports",
        outcome="Return correct SQLite queries for " + ", ".join(ids) + ".",
        architecture=SCHEMA,
        decisions="Preserve latest versions across owner changes, check empty rows, exact cutoffs and ties.",
        scope="Only the requested queries.",
        permissions=OUTPUT,
        checkpoint="Track completed IDs mentally for this one response.",
        gates=[
            "Lab compares each ordered row set with an independent Python oracle on fixed and generated SQLite data. All must match."
        ],
        criteria=[
            dict(
                id=k,
                expect=s,
                risks=["boundary", "invariant"],
                tests={
                    "integration": "SQLite fixture verifies exact ordered rows.",
                    "property": "Vary duplicates, ownership, ties and empty accounts. Superseded events must never affect results.",
                },
            )
            for k, s in specs.items()
        ],
    )
    return subprocess.check_output(
        [sys.executable, str(SKILL / "scripts/render.py"), "-"],
        input=json.dumps(plan),
        text=True,
    )


def fixtures(seed):
    yield 0, []
    yield 3, []
    yield (
        5,
        [
            (1, "a", 1, "pay", 11, 11),
            (2, "a", 2, "refund", 10, 10),
            (3, "b", 3, "pay", 9, 20),
            (4, "c", 3, "pay", 9, 20),
            (5, "d", 4, "refund", 4, 20),
            (6, "e", 4, "pay", 4, 21),
            (7, "f", 1, "refund", 1, 15),
            (8, "f", 1, "pay", 2, 25),
            (9, "g", 3, "refund", 18, 10),
        ],
    )
    rng = random.Random(seed)
    for _ in range(48):
        n = rng.randint(1, 9)
        rows = [
            (
                s,
                "R" + str(rng.randrange(20)),
                rng.randint(1, n),
                rng.choice(["pay", "refund"]),
                rng.choice([1, 10, 100, 100, 3000000000]),
                rng.choice([1, 9, 10, 11, 18, 19, 20, 21, 22, 25, 31]),
            )
            for s in range(rng.randrange(1, 55))
        ]
        rng.shuffle(rows)
        yield n, rows


def oracle(n, rows, day):
    latest = {r[1]: r for r in sorted(rows)}
    out = {k: [] for k in SPECS}
    for i in range(1, n + 1):
        own = [r for r in latest.values() if r[2] == i]

        def net(group):
            return sum(r[4] if r[3] == "pay" else -r[4] for r in group)

        out["A1"].append((i, len(own)))
        out["A2"].append((i, net(own)))
        amount = net(r for r in own if 10 <= r[5] <= day)
        if amount < 0:
            out["A3"].append((i, amount))
        pays = [r for r in own if r[3] == "pay"]
        if pays:
            out["A4"].append((i, max(pays, key=lambda r: (r[5], r[0]))[1]))
        if {r[3] for r in own if r[5] <= day} == {"refund"}:
            out["A5"].append((i,))
    return out


def authorize(op, arg, fn, *rest):
    if op == sqlite3.SQLITE_SELECT or (
        op == sqlite3.SQLITE_READ and arg in {"accounts", "events"}
    ):
        return sqlite3.SQLITE_OK
    if op == sqlite3.SQLITE_FUNCTION and fn in {
        "max",
        "min",
        "sum",
        "count",
        "coalesce",
        "ifnull",
        "row_number",
        "rank",
        "dense_rank",
        "first_value",
        "iif",
        "abs",
        "nullif",
        "total",
        "last_value",
    }:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def evaluate(queries, seed, day):
    failed = {}
    for num, (n, rows) in enumerate(fixtures(seed)):
        answers = oracle(n, rows, day)
        con = sqlite3.connect(":memory:")
        try:
            con.executescript(
                "CREATE TABLE accounts(id INTEGER PRIMARY KEY); CREATE TABLE events(seq INTEGER PRIMARY KEY,ref TEXT,owner INTEGER,kind TEXT,cents INTEGER,day INTEGER);"
            )
            con.executemany(
                "INSERT INTO accounts VALUES(?)", [(i + 1,) for i in range(n)]
            )
            con.executemany("INSERT INTO events VALUES(?,?,?,?,?,?)", rows)
            con.execute("PRAGMA query_only=ON")
            con.execute("PRAGMA temp_store=MEMORY")
            con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 50000)
            con.setlimit(sqlite3.SQLITE_LIMIT_COLUMN, 64)
            con.set_authorizer(authorize)
            for k, q in queries.items():
                if k in failed:
                    continue
                ticks = iter(range(300))
                con.set_progress_handler(
                    lambda ticks=ticks: next(ticks, None) is None, 1000
                )
                try:
                    got = con.execute(q).fetchmany(n + 2)
                    if got != answers[k]:
                        failed[k] = [num, "row mismatch"]
                except (sqlite3.Error, ValueError, OverflowError) as exc:
                    failed[k] = [num, type(exc).__name__]
        finally:
            con.close()
    return failed


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate ID")
    return dict(pairs)


def score(text, ids, seed, day):
    try:
        queries = json.loads(text, object_pairs_hook=unique)
        if (
            not isinstance(queries, dict)
            or set(queries) != set(ids)
            or any(
                not isinstance(q, str)
                or len(q) > 5000
                or not re.match(r"(?i)^\s*(select|with)\b", q)
                for q in queries.values()
            )
        ):
            raise ValueError("invalid submission")
    except (ValueError, RecursionError):
        return dict(passed=False, invalid_format=True)
    try:
        result = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).resolve())],
            input=json.dumps([queries, seed, day]),
            capture_output=True,
            text=True,
            timeout=6,
            env={},
        )
        if result.returncode:
            return dict(passed=None, grader_error=True)
        failed = json.loads(result.stdout)
    except (ValueError, subprocess.TimeoutExpired):
        return dict(passed=None, grader_error=True)
    return dict(
        passed=not failed, failed=failed, fixtures=51, correct=len(ids) - len(failed)
    )


if __name__ == "__main__":
    import resource

    resource.setrlimit(resource.RLIMIT_CPU, (4, 4))
    print(json.dumps(evaluate(*json.load(sys.stdin))))
