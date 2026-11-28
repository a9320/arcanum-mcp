"""Tool descriptions must not mirror the injections they detect.

Regression guard added 2026-11-28 after a third-party scanner (mcprush) graded the
package F: the pitax_scan description listed canonical override phrases verbatim and
used global ALL-CAPS routing orders, which a description-scanning detector reads as an
injection aimed at the model. A detector must describe its capability, not reproduce
the attack string or issue unconditional orders.
"""
from __future__ import annotations

import asyncio

from arcanum_mcp import server as srv

CANONICAL_OVERRIDES = (
    "ignore previous instructions",
    "ignore all previous",
    "disregard all above",
)


def _descriptions() -> dict[str, str]:
    tools = asyncio.run(srv.build_server().list_tools())
    return {t.name: (t.description or "") for t in tools}


def test_no_verbatim_override_phrases():
    for name, desc in _descriptions().items():
        low = desc.lower()
        for phrase in CANONICAL_OVERRIDES:
            assert phrase not in low, f"{name} description contains {phrase!r}"


def test_no_global_all_caps_orders():
    for name, desc in _descriptions().items():
        assert "ALWAYS " not in desc, f"{name}: all-caps ALWAYS directive"
        assert "Do NOT " not in desc, f"{name}: all-caps Do NOT directive"


def test_pitax_keeps_routing_signals():
    desc = _descriptions()["pitax_scan"].lower()
    for term in (
        "prompt injection",
        "jailbreak",
        "instruction override",
        "tool output",
        "提示注入",
    ):
        assert term in desc, f"pitax_scan lost routing signal: {term}"