"""T36 hardening tests: ARCA_SPARK_PATH validation in _import_chain (0.3.7).

Covers the four required regressions plus the optional allow-list:
- missing path -> not prepended, behaviour unchanged
- existing dir without a codeark package -> not prepended, warns
- valid checkout (codeark/__init__.py) -> still prepended, imports first
- invalid path + normally importable module -> baseline import unaffected
- path already on sys.path -> no duplicate prepend
- ARCA_SPARK_ALLOWED_PREFIXES allow/deny
"""
from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import pytest

from arcanum_mcp.server import _import_chain

MISSING_PAIRS = [("t36_definitely_missing_module", "attr")]


@pytest.fixture
def engine_env(monkeypatch, tmp_path):
    """Isolate ARCA_SPARK_PATH/sys.path/sys.modules around each test.

    Drops any real codeark source directories from sys.path and unloads
    codeark*/codeark_pitax* modules so import order is fully controlled;
    restores everything on teardown.
    """
    monkeypatch.delenv("ARCA_SPARK_ALLOWED_PREFIXES", raising=False)
    saved_path = list(sys.path)
    top = ("codeark", "codeark_pitax")
    saved_mods = {k: v for k, v in sys.modules.items() if k.split(".")[0] in top}
    for k in list(saved_mods):
        del sys.modules[k]
    sys.path[:] = [
        p for p in sys.path if not (Path(p) / "codeark" / "__init__.py").is_file()
    ]
    yield tmp_path
    for k in [k for k in list(sys.modules) if k.split(".")[0] in top]:
        del sys.modules[k]
    sys.modules.update(saved_mods)
    sys.path[:] = saved_path


def _make_checkout(root: Path) -> Path:
    spark = root / "spark-checkout"
    pkg = spark / "codeark"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "t36_probe.py").write_text("T36_MARKER = 't36-ok'\n", encoding="utf-8")
    return spark


def test_spark_path_missing_dir_not_prepended(engine_env, monkeypatch):
    missing = engine_env / "does-not-exist"
    monkeypatch.setenv("ARCA_SPARK_PATH", str(missing))
    assert _import_chain(MISSING_PAIRS) is None
    assert str(missing) not in sys.path


def test_spark_path_without_codeark_package_warns_and_skips(
    engine_env, monkeypatch, caplog
):
    monkeypatch.setenv("ARCA_SPARK_PATH", str(engine_env))
    with caplog.at_level(logging.WARNING, logger="arcanum_mcp.server"):
        assert _import_chain(MISSING_PAIRS) is None
    assert any("codeark" in rec.getMessage() for rec in caplog.records)
    assert str(engine_env) not in sys.path


def test_spark_path_valid_checkout_prepends_and_imports(engine_env, monkeypatch):
    spark = _make_checkout(engine_env)
    monkeypatch.setenv("ARCA_SPARK_PATH", str(spark))
    pairs = [
        ("t36_definitely_missing_module", "attr"),
        ("codeark.t36_probe", "T36_MARKER"),
    ]
    assert _import_chain(pairs) == "t36-ok"
    assert sys.path[0] == str(Path(spark).resolve())


def test_spark_path_invalid_keeps_baseline_import(engine_env, monkeypatch):
    monkeypatch.setenv("ARCA_SPARK_PATH", str(engine_env / "nope"))
    pairs = [("t36_definitely_missing_module", "attr"), ("json", "dumps")]
    assert _import_chain(pairs) is json.dumps
    assert str(engine_env / "nope") not in sys.path


def test_spark_path_pointing_at_file_rejected(engine_env, monkeypatch):
    plain = engine_env / "plain.txt"
    plain.write_text("not a checkout", encoding="utf-8")
    monkeypatch.setenv("ARCA_SPARK_PATH", str(plain))
    assert _import_chain(MISSING_PAIRS) is None
    assert str(plain) not in sys.path


def test_spark_path_already_on_syspath_no_duplicate(engine_env, monkeypatch):
    spark = _make_checkout(engine_env)
    resolved = str(Path(spark).resolve())
    monkeypatch.setenv("ARCA_SPARK_PATH", str(spark))
    sys.path.insert(0, resolved)
    assert _import_chain(MISSING_PAIRS) is None
    assert sys.path.count(resolved) == 1


def test_allowed_prefixes_pass(engine_env, monkeypatch):
    spark = _make_checkout(engine_env)
    monkeypatch.setenv("ARCA_SPARK_PATH", str(spark))
    monkeypatch.setenv("ARCA_SPARK_ALLOWED_PREFIXES", str(engine_env))
    pairs = [
        ("t36_definitely_missing_module", "attr"),
        ("codeark.t36_probe", "T36_MARKER"),
    ]
    assert _import_chain(pairs) == "t36-ok"


def test_allowed_prefixes_deny(engine_env, monkeypatch, caplog):
    spark = _make_checkout(engine_env)
    monkeypatch.setenv("ARCA_SPARK_PATH", str(spark))
    monkeypatch.setenv("ARCA_SPARK_ALLOWED_PREFIXES", str(engine_env / "elsewhere"))
    with caplog.at_level(logging.WARNING, logger="arcanum_mcp.server"):
        assert _import_chain(MISSING_PAIRS) is None
    assert any(
        "ARCA_SPARK_ALLOWED_PREFIXES" in rec.getMessage() for rec in caplog.records
    )
    assert str(Path(spark).resolve()) not in sys.path