"""Packaging hygiene: sdist-shipped eval docs must not leak local absolute paths."""

from __future__ import annotations

import re
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"

PATTERNS = [
    re.compile(r"(?i)\b[a-z]:\\"),                  # Windows drive-letter path
    re.compile("/" + "Users" + r"/[^/\s]+/"),       # macOS home
    re.compile("/" + "home" + r"/[^/\s]+/"),        # Linux home
]


def test_eval_docs_have_no_local_absolute_paths():
    offenders = []
    for path in sorted(EVAL_DIR.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for pattern in PATTERNS:
            for match in pattern.finditer(text):
                offenders.append(f"{path.relative_to(EVAL_DIR)}: {match.group(0)}")
    assert not offenders, "\n".join(offenders)
