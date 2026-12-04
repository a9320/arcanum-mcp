# Changelog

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
