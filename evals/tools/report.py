#!/usr/bin/env python3
"""Build one interactive HTML report from all saved runs and usage snapshots.

The report contains your private usage counts, so it is written outside the
repository. It is self-contained: it needs no server and no network.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from skill_usage import SNAPSHOTS
from store import ROOT, load_runs

TEMPLATE = Path(__file__).with_name("report_template.html")
OUTPUT = SNAPSHOTS.parent / "report.html"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    data = {
        "built": date.today().isoformat(),
        "root": str(ROOT),
        "runs": load_runs(),
        "usage": [json.loads(p.read_text()) for p in sorted(SNAPSHOTS.glob("*.json"))],
        "method": (ROOT / "evals" / "METHODOLOGY.md").read_text(),
    }
    # "<" is escaped so that no saved answer can close the script element.
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(TEMPLATE.read_text().replace("__DATA__", text))
    print(f"{len(data['runs'])} runs, {len(data['usage'])} usage snapshots")
    print(f"report {args.output}")


if __name__ == "__main__":
    main()
