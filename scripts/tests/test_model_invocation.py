"""Skills that agents must be able to invoke on their own stay model-invocable."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
LENS = "plugins/variant-explorer/skills/explore-variants/references/lenses"


@pytest.mark.parametrize(
    "path",
    ["skills/acceptance-criteria/SKILL.md", f"{LENS}/acceptance-criteria.md"],
)
def test_acceptance_criteria_is_model_invocable(path: str) -> None:
    frontmatter = (ROOT / path).read_text().split("---\n")[1]
    assert "disable-model-invocation" not in frontmatter
