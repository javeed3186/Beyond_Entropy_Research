"""Run the draft-0.5 tool tests (synthetic data only): python -I -B run_tests.py [-v] [pattern]

Environment:
  P2_REF_DIR        read-only reference copies (create with prepare_ref_dir.py); default ../ro_copies
  P2_TEST_RUNS_DIR  directory for test working files; default tests/_runs
Both must lie OUTSIDE any git repository: the runner refuses otherwise, so tests never write into the project.
Test working files go to <runs dir>/<UTC timestamp>/ (never deleted by the tests)."""
import os
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

here = Path(__file__).resolve().parent


def inside_git_repo(p: Path) -> bool:
    p = p.resolve()
    return any((q / ".git").exists() for q in [p, *p.parents])


ref = Path(os.environ.get("P2_REF_DIR") or here.parent / "ro_copies")
runs = Path(os.environ.get("P2_TEST_RUNS_DIR") or here / "_runs")
for name, p in (("P2_REF_DIR", ref), ("P2_TEST_RUNS_DIR", runs)):
    probe = p if p.exists() else p.parent
    if inside_git_repo(probe):
        sys.exit(f"REFUSING: {name} ({p}) is inside a git repository; set it to a directory outside the project")
if not ref.exists():
    sys.exit(f"REFUSING: reference directory {ref} does not exist (create it with prepare_ref_dir.py)")
os.environ["P2_REF_DIR"] = str(ref)
os.environ["P2_TEST_RUNS_DIR"] = str(runs)
os.environ["P2_TEST_SESSION"] = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
sys.dont_write_bytecode = True
sys.path.insert(0, str(here))
pattern = next((a for a in sys.argv[1:] if not a.startswith("-")), "test_*.py")
suite = unittest.TestLoader().discover(str(here), pattern=pattern)
res = unittest.TextTestRunner(verbosity=2 if "-v" in sys.argv else 1).run(suite)
sys.exit(0 if res.wasSuccessful() else 1)
