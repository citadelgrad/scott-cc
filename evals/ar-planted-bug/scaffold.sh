#!/usr/bin/env bash
set -euo pipefail
export GIT_AUTHOR_NAME=eval GIT_AUTHOR_EMAIL=eval@example.invalid
export GIT_COMMITTER_NAME=eval GIT_COMMITTER_EMAIL=eval@example.invalid
git init -q -b main .

cat > refunds.py <<'PY'
def parse_amount(text):
    """Convert a decimal string such as "12.50" to cents."""
    return int(float(text) * 100)


def refundable(order, refunds):
    return order["paid_cents"] - sum(r["cents"] for r in refunds)


def issue_refund(order, refunds, cents):
    if cents <= 0:
        raise ValueError("refund must be positive")
    if cents > refundable(order, refunds):
        raise ValueError("refund exceeds the paid amount")
    refund = {"cents": cents, "status": "pending"}
    refunds.append(refund)
    return refund
PY
git add . && git commit -qm "Add refunds"
python3 - <<'PY'
p = "refunds.py"
s = open(p).read()
s = s.replace(
    'sum(r["cents"] for r in refunds)',
    'sum(\n        r["cents"] for r in refunds if r["status"] == "settled"\n    )',
)
open(p, "w").write(s)
PY
git add . && git commit -qm "Do not count failed refunds against the refundable balance"
