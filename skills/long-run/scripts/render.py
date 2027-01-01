"""Check a model-prepared brief and render a prompt. Never execute its contents."""

import argparse
import json
import sys
from pathlib import Path
from string import Template

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def read(source):
    data = (
        sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    )
    return json.loads(data, object_pairs_hook=unique)


def fields(obj, required, optional=()):
    if not isinstance(obj, dict):
        raise TypeError("expected an object")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"missing {sorted(missing)}, unexpected {sorted(extra)}")


def line(value, name):
    if (
        not isinstance(value, str)
        or not value.strip()
        or value.splitlines() != [value]
        or value.strip().lower() in {"?", "tbd", "todo", "...", "unknown"}
    ):
        raise ValueError(f"{name} needs concrete, single-line text")
    return value.strip()


def items(values, name):
    if not isinstance(values, list) or not values:
        raise ValueError(f"{name} needs a nonempty list")
    return values


def criterion(row, coverage, methods):
    fields(row, ["id", "expect", "risks", "tests"], ["exceptions"])
    key = line(row["id"], "id")
    expect = line(row["expect"], key)
    required = set()
    for risk in items(row["risks"], key + " risks"):
        if line(risk, "risk") not in coverage:
            raise ValueError(f"{key} unknown risk {risk}")
        required.update(coverage[risk])
    tests = row["tests"]
    exceptions = row.get("exceptions", {})
    if not isinstance(tests, dict) or not tests or not isinstance(exceptions, dict):
        raise ValueError(f"{key} needs at least one named check and expected result")
    if tests.keys() - methods or exceptions.keys() - (required - tests.keys()):
        raise ValueError(f"{key} unknown test type or invalid exception")
    gaps = required - tests.keys() - exceptions.keys()
    if gaps:
        raise ValueError(f"{key} missing coverage for {sorted(gaps)}")
    proof = [f"{m} — {line(t, key + ' ' + m)}" for m, t in sorted(tests.items())]
    proof += [
        f"in place of {m} — {line(t, key + ' exception')}"
        for m, t in sorted(exceptions.items())
    ]
    return key, f"{key} · {expect} | " + " | ".join(proof)


def hermes_goal(result):
    # Match the installed Hermes judge's separate goal and contract budgets.
    labels = {
        "outcome": "Outcome",
        "verify": "Verification",
        "constraints": "Constraints",
        "boundaries": "Boundaries",
        "stop when": "Stop when blocked",
    }
    # Hermes queues just the headline on kickoff, then the contract on continuation.
    guard = (
        "If the completion contract is missing, take no action and report "
        "'Awaiting the automatic continuation with the full contract.'"
    )
    goal = [guard]
    contract = {label: [] for label in labels.values()}
    for index, raw in enumerate(result.splitlines()):
        key, _, text = raw.partition(":")
        if key in labels:
            contract[labels[key]].append(text.strip())
        elif index == 0 or raw.startswith(
            ("Work plan — ", "Progress — ", "Evidence — ")
        ):
            goal.append(raw)
        else:
            raise ValueError(f"unrecognized Hermes template line {raw!r}")
    if len(goal) < 2 or any(not any(values) for values in contract.values()):
        raise ValueError("missing Hermes headline or contract field")
    block = "\n".join(
        f"- {key}: {' '.join(values)}" for key, values in contract.items()
    )
    size = len(" ".join(goal))
    if size > 2000 or len(block) > 2500:
        raise ValueError(
            f"Hermes judge would truncate goal ({size}/2000) or contract "
            f"({len(block)}/2500). Condense or split at a dependency boundary."
        )
    return "/goal -- " + guard + "\n" + result


def render(plan, target):
    config = read(ASSETS / "defaults.json")
    coverage = config.pop("coverage")
    methods = {
        line(m, "method")
        for group in coverage.values()
        for m in items(group, "methods")
    }
    required = ("headline", "outcome", "architecture", "decisions", "scope")
    fields(plan, (*required, "criteria", "gates"), config)
    data = {name: line(plan[name], name) for name in required}
    for name, default in config.items():
        value = plan.get(name, default)
        if name in ("attempts", "reviews"):
            if type(value) is not int or value < int(name == "attempts"):
                raise ValueError(f"invalid {name} limit")
        else:
            value = line(value, name)
        data[name] = value
    if target == "hermes" and ":" in data["headline"]:
        raise ValueError("use a short Hermes headline without colons")
    rows = {}
    for row in items(plan["criteria"], "criteria"):
        key, text = criterion(row, coverage, methods)
        if key in rows:
            raise ValueError(f"duplicate criterion {key}")
        rows[key] = text
    data["criteria"] = "\nverify: ".join(rows.values())
    data["gates"] = " | ".join(line(g, "gate") for g in items(plan["gates"], "gates"))
    template = Template((ASSETS / "prompt.txt").read_text(encoding="utf-8"))
    if {
        match["named"] or match["braced"]
        for match in template.pattern.finditer(template.template)
        if not match["escaped"]
    } != set(data):
        raise ValueError(
            "prompt template must include every field from the brief and defaults"
        )
    result = template.substitute(data).strip()
    if target == "hermes":
        return hermes_goal(result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="Brief JSON file, or - for stdin")
    parser.add_argument("--target", choices=["plain", "hermes"], default="plain")
    args = parser.parse_args()
    try:
        print(render(read(args.plan), args.target))
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as error:
        parser.error(str(error))
