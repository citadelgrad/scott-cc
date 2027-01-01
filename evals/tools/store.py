"""Saved eval runs: one self-contained JSON file for each run in evals/runs."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "evals" / "runs"
SKIP = {"__pycache__", ".DS_Store"}


def read_files(folder: Path) -> dict[str, str]:
    """Return the text of each file below a folder, by relative path."""
    return {
        str(path.relative_to(folder)): path.read_text(errors="replace")
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not SKIP & set(path.parts)
    }


def fingerprint(files: dict[str, str]) -> str:
    """Hash names and contents, so that any edit gives a new value."""
    data = json.dumps(files, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()[:12]


def case_identity(root: Path, name: str) -> dict:
    """Record exactly which case files and which skill files a run used."""
    files = read_files(root / "evals" / name)
    skill = re.search(r"^tags:\s*\[([\w-]+)", files["prompt.md"], re.MULTILINE)
    if not skill:
        raise ValueError(f"{name}: the first tag in prompt.md must name the skill")
    return {
        "skill": skill[1],
        "case_sha": fingerprint(files),
        "skill_sha": fingerprint(read_files(root / "skills" / skill[1])),
        "files": files,
    }


def load_runs() -> list[dict]:
    """Return all saved runs, oldest first."""
    runs = [json.loads(path.read_text()) for path in RUNS.glob("*.json")]
    return sorted(runs, key=lambda run: run["started_at"])


def save_run(entry: dict) -> Path:
    RUNS.mkdir(exist_ok=True)
    path = RUNS / f"{entry['id']}.json"
    with path.open("x") as handle:  # never overwrite an earlier run
        json.dump(entry, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    return path
