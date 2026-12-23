"""The documented hook inventory must match hooks/hooks.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _config() -> dict:
    return json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]


def test_terminal_bell_is_removed() -> None:
    assert "Stop" not in _config()
    assert not (ROOT / "hooks" / "terminal_bell.sh").exists()
    for name in ("README.md", "QUICK-START.md"):
        assert "terminal-bell" not in (ROOT / name).read_text()


def test_stated_hook_count_matches_config() -> None:
    commands = {
        hook["command"]
        for entries in _config().values()
        for entry in entries
        for hook in entry["hooks"]
    }
    stated = f"{len(commands)} hooks"
    for name in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        assert stated in (ROOT / name).read_text()
