---
name: ber-run-tests
description: Use after any code or protocol change in Beyond Entropy V2 (scripts/v2_data, scripts/v2_phase1, scripts/v2_screening, the SP-v1 bundle) and before writing any completion report. Runs the three V2 test suites in their correct virtual environments, records a baseline, and verifies the SP-v1 manifest.
---

# Run the V2 test suites

Run from the repository root `D:\Beyond_Entropy_Research` in the Bash tool. Each suite needs its own environment, so
**do not swap them**.

| Suite | Environment (why) | Command |
|---|---|---|
| Screening workflow and SP-v1 | `.venv` (has openpyxl) | `.venv/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_screening/tests` |
| Phase 1A data layer | `.venv-v2` (CPython 3.14, trafilatura, langdetect) | `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_data/tests` |
| Phase 1 collection / archive fallback | `.venv-v2` | `.venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_phase1/tests` |

**SP-v1 bundle check:**
`.venv-v2/Scripts/python.exe -I -B scripts/v2_screening/protocol/build_sp_manifest.py --verify`. It must print
`"valid": true`.
- **Do not run it without `--verify`** unless the command approves rebuilding the draft manifest.
- **Never run `--freeze`** without the researcher's explicit approval.

## Procedure
1. **Baseline before the change:** run all three suites and note the counts (`Ran N tests … OK`).
2. **After the change:** run them again.
   - **New behaviour needs new tests** in a new file (for example `test_<topic>_<YYYYMMDD>.py`).
   - **Existing tests:** don't edit an existing test just to make it pass. If one fails because of an *intended*
     behaviour change, say so explicitly and get the change authorised. Prefer keeping compatibility (for example
     error wording) over editing old tests.
3. **Use only synthetic data in tests** (`SYN-` IDs, `example.org` URLs, temporary directories). Tests must never read
   or write the live collection tables or V1 files.
4. **Report:** a table with suite, command, passed and failed counts, the baseline counts, and any intermediate
   failure and how it was fixed.
   - **Coverage:** state "coverage not available". The `coverage` package is not installed; install it only
     after the researcher explicitly says yes.
5. **Say what the tests can't show:** they verify the tool's encoding of rules, not human judgement.

## Do not
- install or upgrade packages in `venv/`, `.venv/`, `.venv-1/`, `.venv-v2/` or the system Python (ask the researcher
  first, every time);
- run V1 tests or touch V1 files.
