# Changelog

## 0.3.9 — 2026-12-05

### Packaging hygiene
- Rewrote the README `UV_CACHE_DIR` example in portable form (`%LOCALAPPDATA%\uv-cache` on Windows, or a path on another volume); no drive-letter absolute paths remain in README.
- Extended `tests/test_no_local_paths.py` to scan `README.md` in addition to `eval/**/*.md`, with a regression assertion against the removed cache-path example; eval coverage unchanged, zero allowlist.
- Version bump 0.3.8 → 0.3.9.

### Compatibility
- No code, tool, schema or runtime behavior changes.
- Test suite: all green with the new README regression test (see T43 receipt for counts).

## 0.3.8 — 2026-12-04

### Packaging hygiene
- Removed four build-machine absolute paths (`D:\desk-top\copilot-eval-run\…`) from `eval/routing-results-20261107-instructed.md` and `eval/routing-results-20261109-n3.md`; the sdist no longer discloses that local path.
- Added `tests/test_no_local_paths.py` to prevent drive-letter or user-home absolute paths in `eval/*.md` (sdist-shipped docs).

### Compatibility
- No code, tool, schema or runtime behavior changes.
- Test suite: 130 passed, 3 skipped.

## 0.3.7 — 2026-12-04

### Security
- Hardened the `ARCA_SPARK_PATH` import-chain fallback: the path must resolve to an existing directory containing `codeark/__init__.py`; optional `ARCA_SPARK_ALLOWED_PREFIXES` (`os.pathsep`-separated) restricts which checkouts may participate. Invalid paths are rejected with a warning instead of being prepended to `sys.path`.
- Added 8 tests: missing directory, no `codeark` package, valid checkout, invalid path keeps baseline import, path pointing at a file, already on `sys.path` (no duplicate), allowed-prefix pass and deny.

### Metadata
- Added `[project.urls]` Homepage and Repository.

### Compatibility
- Tool names, descriptions, schemas and default behavior unchanged.
- `requires-python >=3.11`; dependencies `mcp>=1.9,<2` and `codeark-pitax>=0.2.2` unchanged.
- Test suite: 129 passed, 3 skipped.
