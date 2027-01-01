"""Post-hoc Hermes acceptance audit, without creating or activating any goal."""

from pathlib import Path
import re
import sys


def hermes_audit(answer):
    source = Path.home() / ".hermes/hermes-agent"
    sys.path.insert(0, str(source))
    try:
        from importlib import import_module

        parse_contract = import_module("hermes_cli.goals").parse_contract
    except ImportError:
        return {"compatible": None, "reason": "Hermes parser unavailable"}
    finally:
        sys.path.pop(0)
    goals = re.findall(r"(?ms)^\s*/goal -- (.*?)(?=^```|^/goal -- |\Z)", answer)
    if not goals:
        return {"compatible": False, "reason": "missing literal /goal -- command"}
    blocks = []
    for goal in goals:
        headline, contract = parse_contract(goal.strip())
        block = contract.render_block()
        blocks.append(
            {
                "goal_chars": len(headline),
                "contract_chars": len(block),
                "all_fields": all(contract.to_dict().values()),
                "within_limits": 0 < len(headline) <= 2000 and len(block) <= 2500,
                "lost_contract_chars": max(0, len(block) - 2500),
            }
        )
    return {
        "compatible": all(b["all_fields"] and b["within_limits"] for b in blocks),
        "blocks": blocks,
    }
