#!/usr/bin/env bash
set -euo pipefail
mkdir -p src tests
cat > src/slugs.py <<'PY'
import re


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("title has no usable characters")
    return slug[:40]
PY
cat > tests/test_smoke.txt <<'TXT'
Tests use the standard library unittest module. Run: python3 -m unittest discover -s tests
TXT
