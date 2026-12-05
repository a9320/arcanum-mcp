"""Packaging hygiene: README and sdist-shipped eval docs must not leak local absolute paths.

Coverage (T43, 2026-12-05): extended from ``eval/**/*.md`` only to also scan the
top-level ``README.md`` (sdist/PyPI description source), with a regression
assertion against the removed drive-letter ``UV_CACHE_DIR`` example (anchor
string is concatenated so this test does not match itself). Zero allowlist.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = ROOT / "eval"
README = ROOT / "README.md"

PATTERNS = [
    re.compile(r"(?i)\b[a-z]:\\"),                  # Windows drive-letter path
    re.compile("/" + "Users" + r"/[^/\s]+/"),       # macOS home
    re.compile("/" + "home" + r"/[^/\s]+/"),        # Linux home
]


def _offenders(path: Path, relative_to: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return [
        f"{path.relative_to(relative_to)}: {match.group(0)}"
        for pattern in PATTERNS
        for match in pattern.finditer(text)
    ]


def test_eval_docs_have_no_local_absolute_paths():
    offenders = []
    for path in sorted(EVAL_DIR.rglob("*.md")):
        offenders.extend(_offenders(path, EVAL_DIR))
    assert not offenders, "\n".join(offenders)


def test_readme_has_no_local_absolute_paths():
    offenders = _offenders(README, ROOT)
    assert not offenders, "\n".join(offenders)
    # Regression anchor: the pre-0.3.9 UV_CACHE_DIR example must not come back.
    # Concatenated (repo convention, cf. PATTERNS) to avoid self-matching greps.
    text = README.read_text(encoding="utf-8")
    assert ("D:" + "\\tools\\uv-cache") not in text
