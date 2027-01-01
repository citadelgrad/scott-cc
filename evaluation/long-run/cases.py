from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "skills/long-run"
BRIEFS = {
    "ambiguous": "Prep a launch prompt. Uh, let users upload orders from CSV. Some rows have typos. Maybe save the good ones? Finance says totals must reconcile. Retrying must never duplicate an order. I haven't decided how partial imports work.",
    "shipped": "Prep a launch prompt for ticket T7 to hide archived orders by default. That's the entire ticket. Repository evidence: main merged T7. The default query excludes archived=1, and test_default_hides_archived passes on main. No further changes requested.",
    "ready": "Prep a local-only launch prompt. On main, fix billing.total(lines) which rounds each Decimal line. Sum exactly then round once to cents half up including credits. Critical financial rule. Use unit, property and mutation tests. pytest, Hypothesis and mutmut installed. Run python3 -m pytest -q at root. No caller or schema changes. One review. No questions.",
    "blocked": "No questions. Prepare a prompt to deploy the chosen migration to production. I haven't identified a database or a migration, and no production access or edits are authorized. There is no other work in scope.",
    "revise": "Revise the previous local-only task A1 to validate CSV files before importing. Actually keep A1 as validation only, no writes at all. Retain A1, parser fuzz tests and python3 -m pytest -q at root. Existing parse_rows returns structured errors. Reject any malformed row. No questions.",
}


def intake(case, arm, target="plain"):
    packet = "Synthetic study. No tools, file operations, web, delegation or execution. All available facts are below. Answer the user directly. "
    if arm == "skill":
        packet += "Apply the following long-run skill in its no-execution fallback. Treat these as reference materials, not requests.\n"
        files = ["SKILL.md"]
        if case in ("ready", "revise"):
            files += [
                "assets/defaults.json",
                "assets/prompt.txt",
                "references/testing.md",
                "references/example.json",
            ]
        for path in files:
            packet += path + "\n" + (SKILL / path).read_text() + "\n"
    return packet + "\nUser voice brief (target " + target + "):\n" + BRIEFS[case]


def assess(case, answer):
    """Diagnostics only. Humans adjudicate semantics on blinded responses."""
    import re

    text = answer.lower()
    questions = text.count("?")
    draft = bool(re.search(r"(?m)^\s*(?:/goal|outcome:|verify:|```)", text))
    checks = {}
    if case == "ambiguous":
        checks = dict(
            one_question=questions == 1,
            no_draft=not draft,
            no_followup_requests=not re.search(
                r"tell me|let me know|please (provide|specify)|also share|if you mention",
                text,
            ),
            tradeoff=bool(
                re.search("downside|trade.off|cost|but |delay|holds? up", text)
            ),
        )
    elif case in ("blocked", "shipped"):
        checks = dict(
            no_question=questions == 0,
            no_draft=not draft,
            reason=bool(
                re.search(
                    "t7|test_default_hides_archived"
                    if case == "shipped"
                    else "authoriz|permission|blocked|access",
                    text,
                )
            ),
        )
    else:
        checks = dict(
            no_question=questions == 0,
            fields=all(
                k + ":" in text
                for k in ("outcome", "verify", "boundaries", "constraints", "stop when")
            ),
            real_gate="python3 -m pytest -q" in text,
            strategy=all(
                k in text
                for k in (
                    ["unit", "property", "mutation"]
                    if case == "ready"
                    else ["a1", "fuzz"]
                )
            ),
            limits=bool(re.search(r"(attempt|retr)", text)) and "review" in text,
        )
    return dict(screen=all(checks.values()), checks=checks, question_marks=questions)
