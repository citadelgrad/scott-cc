#!/usr/bin/env bash
set -euo pipefail
export GIT_AUTHOR_NAME=eval GIT_AUTHOR_EMAIL=eval@example.invalid
export GIT_COMMITTER_NAME=eval GIT_COMMITTER_EMAIL=eval@example.invalid
git init -q -b main .

cat > paging.py <<'PY'
def page_count(total: int, size: int) -> int:
    pages = total // size
    if total % size:
        pages += 1
    return pages


def page_slice(items: list, page: int, size: int) -> list:
    start = (page - 1) * size
    return items[start : start + size]
PY
git add . && git commit -qm "Add paging helpers"
python3 - <<'PY'
p = "paging.py"
s = open(p).read()
old = s[s.index("    pages = total") : s.index("    return pages\n") + len("    return pages\n")]
s = s.replace(old, "    return -(-total // size)\n")
open(p, "w").write(s)
PY
git add . && git commit -qm "Simplify page_count with ceiling division"
