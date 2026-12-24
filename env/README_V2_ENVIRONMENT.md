# V2 environment (`.venv-v2/`) — Phase 1A, created 2026-11-24

Isolated from V1. `venv/`, `.venv/`, `.venv-1/` and the system Python were not modified; their `pip freeze`
output was identical before and after this install.

| Item | Value |
|---|---|
| Interpreter | CPython 3.14.7 (system install, `Python314\python.exe`), `python -m venv .venv-v2` |
| Top-level requirements | `env/v2_requirements.in` — trafilatura 2.2.0, langdetect 1.0.9, requests 2.34.2 |
| Constraints | `env/v2_constraints_v1_extraction.txt` — Trafilatura's dependency chain pinned to the V1 `venv/` versions so V2 extraction matches V1 |
| Full lock | `env/v2_requirements.lock.txt` (21 packages + pip 26.2.1) |
| `pip check` | No broken requirements |

Not included on purpose: numpy and pandas (present in V1 `venv/`, not needed by the Phase 1A data layer), and
any test or coverage tooling. Tests use the standard-library `unittest`.

The `scripts/v2_data` modules use only the standard library, except `v2_lang.py` (langdetect).

## Recreate exactly
```
<Python 3.14.7>\python.exe -m venv .venv-v2
.venv-v2\Scripts\python.exe -m pip install -r env\v2_requirements.lock.txt
.venv-v2\Scripts\python.exe -m pip check
```
`.venv-v2/` is not tracked by git; the venv tool writes its own `.gitignore` containing `*`.

## Run the synthetic tests
```
.venv-v2\Scripts\python.exe -I -B -m unittest discover -s scripts\v2_data\tests -v
```

## Known limits
- Installed from PyPI wheels and sdists. The lock pins versions, not hashes. The langdetect 1.0.9 sdist was built
  locally into a wheel. If supply-chain hardening is required later, generate a hash-pinned lock
  (`pip download` + `--require-hashes`).
