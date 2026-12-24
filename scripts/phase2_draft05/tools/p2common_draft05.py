"""Shared definitions for the Phase 2 draft-0.5 annotation tools (not a CLI).

Loaded by the tools through an explicit file path (importlib), so `python -I -B` isolation is kept and no
bytecode is written. Everything here is derived from:
  * codebook draft-0.5 Part A §3-§9 and Part B §3, §5;
  * calibration and annotation protocol draft-0.5 §1-§10;
  * researcher decisions D-07 (annotators use the §3 workbook; Part A §9 long format is produced by script)
    and D-08 (`insufficient_evidence_codes` holds `construct=CODE` entries separated by `;`).

No function in this module reads or writes v0 AI-assisted labels (RB-04).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import re
from pathlib import Path

import numpy as np

# ----------------------------------------------------------------------------------- vocabulary
CONSTRUCTS = ["S_head", "S_body", "D", "F1", "F2", "F3", "F4", "F5"]
SCALES = {"S_head": (0, 1, 2), "S_body": (0, 1, 2, 3, 4), "D": (0, 1, 2),
          "F1": (0, 1), "F2": (0, 1), "F3": (0, 1), "F4": (0, 1), "F5": (0, 1, 2)}
METRIC = {"S_head": "ordinal", "S_body": "ordinal", "D": "ordinal", "F5": "ordinal",
          "F1": "nominal", "F2": "nominal", "F3": "nominal", "F4": "nominal"}
PRIMARY = ["S_head", "S_body", "D"]
QUOTE_CONSTRUCTS = ["S_head", "S_body"]
CODES = ["INSUFFICIENT_BODY", "UNREADABLE", "NOT_AN_ARTICLE", "MULTI_STORY", "OTHER"]   # Part A §6

# Part B §5 / protocol §5.4 thresholds (fixed 2026-11-21; never lowered after results are seen)
A2_POINT = 0.800
A2_CI_LOWER = 0.667
FLOOR = 0.667

INDEPENDENT_PROVENANCE = "INDEPENDENT_HUMAN_BLIND"
TRAINING_PROVENANCE = "HUMAN_TRAINING_NOT_INDEPENDENT"
ADJUDICATED_PROVENANCE = "ADJUDICATED_NOT_FOR_RELIABILITY"
# Researcher decision 2026-11-23: a CALIBRATION round may be analysed PROVISIONALLY before the self-declarations
# are verified. Never allowed for RELIABILITY or TRAINING. Outputs are labelled PROVISIONAL.
PENDING_PROVENANCE = "INDEPENDENT_HUMAN_BLIND_DECLARATION_PENDING"
PENDING_AI_TOOLS = "UNDECLARED"
PENDING_STATUS = "ACCEPTED_PENDING_DECLARATION"
PROVISIONAL_LABEL = "PROVISIONAL — SELF-DECLARATION NOT VERIFIED"

# Protocol §3 workbook layout (must equal the blank template's Items header; checked at run time)
WORKBOOK_COLUMNS = [
    "item_id", "headline", "body",
    "S_head", "S_head_evidence", "S_head_quote_affected",
    "S_body", "S_body_evidence", "S_body_quote_affected",
    "D", "D_evidence", "F1", "F1_rationale", "F2", "F2_evidence", "F3", "F3_evidence",
    "F4", "F4_evidence", "F5", "F5_rationale", "insufficient_evidence_codes", "rationale", "notes", "minutes"]
# Part A §9 long format (must equal templates/ANNOTATION_DATA_TEMPLATE_draft-0.5.csv; checked at run time)
LONG_COLUMNS = [
    "canonical_unit_id", "representative_record_id", "annotator_id", "annotation_round", "construct", "value",
    "insufficient_evidence_code", "rationale", "evidence_span", "quote_affected", "codebook_version",
    "annotation_date", "annotation_provenance", "ai_tools_used", "notes"]
ITEM_KEY_COLUMNS = ["round", "annotator_id", "item_id", "canonical_unit_id", "representative_record_id",
                    "stratum (random/enriched)", "order_seed"]
STRATA = ("random", "enriched")

# per-construct workbook fields
EVIDENCE_FIELD = {"S_head": "S_head_evidence", "S_body": "S_body_evidence", "D": "D_evidence",
                  "F2": "F2_evidence", "F3": "F3_evidence", "F4": "F4_evidence"}
RATIONALE_FIELD = {"F1": "F1_rationale", "F5": "F5_rationale"}       # others use the item-level `rationale`
QUOTE_FIELD = {"S_head": "S_head_quote_affected", "S_body": "S_body_quote_affected"}


# C01 (researcher decision 2026-11-22): the item-level `rationale` field holds one labelled sentence per construct
# that requires a rationale, e.g. "D: headline drops the hedge 'may'; S_body: alarm words recur". F1 and F5 keep
# their own rationale fields. A label is a construct name followed by ':' at the start of the field or after ';'.
LABELLED_RATIONALE_CONSTRUCTS = ["S_head", "S_body", "D", "F2", "F3", "F4"]
_LABEL_RE = re.compile(r"(?:^|;)\s*(S_head|S_body|D|F2|F3|F4)\s*:", re.IGNORECASE)
_CANON = {c.lower(): c for c in LABELLED_RATIONALE_CONSTRUCTS}


def parse_labelled_rationale(text):
    """C01 syntax. Returns (segments {construct: text}, problems [str]).

    Problems (reported as intake notes, never errors): text before the first label, a label given twice, a label
    with no text, a label in a non-canonical case (accepted and normalised)."""
    segs, problems = {}, []
    s = "" if text is None else str(text)
    if not s.strip():
        return segs, problems
    ms = list(_LABEL_RE.finditer(s))
    if not ms:
        return segs, ["rationale has no construct labels (C01 format 'D: ...; S_body: ...')"]
    lead = s[:ms[0].start()].strip(" ;\t\r\n")
    if lead:
        problems.append(f"unlabelled text before the first label: {lead[:60]!r}")
    for i, m in enumerate(ms):
        raw = m.group(1)
        con = _CANON[raw.lower()]
        if raw != con:
            problems.append(f"label {raw!r} normalised to {con!r}")
        end = ms[i + 1].start() if i + 1 < len(ms) else len(s)
        seg = s[m.end():end].strip(" ;\t\r\n")
        if con in segs:
            problems.append(f"label {con} given more than once (first kept)")
            continue
        if not seg:
            problems.append(f"label {con} has no text")
            continue
        segs[con] = seg
    return segs, problems


# D3 (researcher decision 2026-11-22): saving-program metadata, descriptive provenance evidence only.
def xlsx_save_metadata(path):
    """Read docProps/app.xml and docProps/core.xml from an .xlsx without modifying it. Descriptive only: never by
    itself a reason to accept or reject a return."""
    import zipfile
    from xml.etree import ElementTree as ET
    # Only the saving program and timestamps are recorded (D3). The person-name fields of the file (creator,
    # lastModifiedBy) are NOT copied into reports: they can hold an annotator's real name, and annotators are
    # identified by pseudonymous IDs only. Their presence alone is recorded.
    out = {"application": None, "app_version": None, "created": None, "modified": None, "file_mtime_utc": None,
           "person_name_fields_present": [],
           "note": "descriptive provenance evidence only; never by itself a reason to accept or reject a return; "
                   "metadata alone does not establish who entered the values; person-name fields are not recorded"}
    p = Path(path)
    from datetime import datetime, timezone
    out["file_mtime_utc"] = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat()
    with zipfile.ZipFile(p) as z:
        names = set(z.namelist())
        if "docProps/app.xml" in names:
            r = ET.fromstring(z.read("docProps/app.xml"))
            for el in r:
                tag = el.tag.split("}")[-1]
                if tag == "Application":
                    out["application"] = (el.text or "").strip()
                elif tag == "AppVersion":
                    out["app_version"] = (el.text or "").strip()
        if "docProps/core.xml" in names:
            r = ET.fromstring(z.read("docProps/core.xml"))
            for el in r:
                tag = el.tag.split("}")[-1]
                if tag in ("created", "modified"):
                    out[tag] = (el.text or "").strip()
                elif tag in ("creator", "lastModifiedBy") and (el.text or "").strip():
                    out["person_name_fields_present"].append(tag)
    return out


def check_xlsx_file(path):
    """D2: returns are .xlsx only. Raises Refusal for any other format (checked by suffix and by content)."""
    import zipfile
    p = Path(path)
    if p.suffix.lower() != ".xlsx":
        raise Refusal(f"returned file {p.name} is not .xlsx (D2: only Excel Workbook .xlsx returns are accepted)")
    if not zipfile.is_zipfile(p):
        raise Refusal(f"returned file {p.name} is not a valid .xlsx (not a zip package)")
    with zipfile.ZipFile(p) as z:
        if "xl/workbook.xml" not in z.namelist():
            raise Refusal(f"returned file {p.name} is not an Excel workbook package (no xl/workbook.xml; "
                          "e.g. an .ods saved with an .xlsx name)")


def span_required(construct: str, value) -> bool:
    """Part A §8: evidence span required for D>=1, S_body>=2, S_head=2, F2/F3/F4 present."""
    if value is None:
        return False
    return ((construct == "D" and value >= 1) or (construct == "S_body" and value >= 2)
            or (construct == "S_head" and value == 2) or (construct in ("F2", "F3", "F4") and value == 1))


def rationale_required(construct: str, value) -> bool:
    """Part A §8: rationale required with every required span, for F1 present and for any F5 score."""
    if value is None:
        return False
    return span_required(construct, value) or (construct == "F1" and value == 1) or construct == "F5"


# ----------------------------------------------------------------------------------- rounds
ROUND_RE = re.compile(r"^(SYNTH_)?(TRAINING|CALIBRATION_[123]|RELIABILITY)$")
SET_OF_ROUND = {"TRAINING": "TRAINING", "RELIABILITY": "RELIABILITY"}


def parse_round(name: str):
    """Return dict(base, synthetic, independent, set) or raise ValueError.

    Vocabulary: TRAINING, CALIBRATION_1..3 (protocol §5: at most 3 rounds), RELIABILITY (main round).
    The prefix SYNTH_ marks synthetic test data; logic then follows the base round."""
    m = ROUND_RE.match(name or "")
    if not m:
        raise ValueError(f"unknown annotation round {name!r}; allowed: TRAINING, CALIBRATION_1..3, RELIABILITY "
                         "(optionally prefixed SYNTH_ for synthetic test data)")
    base = m.group(2)
    return {"base": base, "synthetic": bool(m.group(1)),
            "independent": base != "TRAINING",            # protocol §1: training allows discussion
            "set": "CALIBRATION" if base.startswith("CALIBRATION") else SET_OF_ROUND[base]}


# ----------------------------------------------------------------------------------- value parsing
INT_RE = re.compile(r"^[+-]?\d+$")


def parse_cell_value(raw, construct):
    """Strict parse of a workbook score cell.

    Returns (value_or_None, error_or_None, note_or_None). Accepted: blank/None; Python int; float with an
    integral value (Excel stores dropdown numbers as floats); a string of digits (dropdown stored as text).
    Rejected: bool, fractions, 'nan', any other text, values outside the construct's scale."""
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        return None, None, None
    note = None
    if isinstance(raw, bool):
        return None, f"{construct}: boolean value {raw!r} is not a score", None
    if isinstance(raw, int):
        v = raw
    elif isinstance(raw, float):
        if not math.isfinite(raw) or raw != int(raw):
            return None, f"{construct}: non-integer value {raw!r}", None
        v = int(raw)
        note = f"{construct}: numeric {raw!r} normalised to {v}"
    elif isinstance(raw, str):
        s = raw.strip()
        if not INT_RE.match(s):
            return None, f"{construct}: value {raw!r} is not an integer", None
        v = int(s)
        if s != raw:
            note = f"{construct}: whitespace stripped from {raw!r}"
    else:
        return None, f"{construct}: unsupported cell type {type(raw).__name__} ({raw!r})", None
    if v not in SCALES[construct]:
        return None, f"{construct}: value {v} outside scale {SCALES[construct]}", None
    return v, None, note


def parse_long_value(s: str, construct: str):
    """Strict parse of a long-format `value` string: '' -> None; canonical integer text only."""
    if s is None:
        raise ValueError("missing value field")
    if s == "":
        return None
    if not re.match(r"^-?\d+$", s):
        raise ValueError(f"value {s!r} for {construct} is not a canonical integer")
    v = int(s)
    if v not in SCALES[construct]:
        raise ValueError(f"value {v} for {construct} outside scale {SCALES[construct]}")
    return v


def parse_codes(raw):
    """D-08 syntax: 'S_body=INSUFFICIENT_BODY; D=INSUFFICIENT_BODY'. Returns (dict, errors).

    Whitespace around entries, '=' and ';' is ignored; an empty trailing ';' is tolerated. Constructs and
    codes are case-sensitive and must be from the codebook vocabulary."""
    out, errors = {}, []
    if raw is None:
        return out, errors
    if not isinstance(raw, str):
        raw = str(raw)
    if raw.strip() == "":
        return out, errors
    parts = [p.strip() for p in raw.split(";")]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    for p in parts:
        if p == "":
            errors.append(f"insufficient_evidence_codes: empty entry in {raw!r}")
            continue
        if p.count("=") != 1:
            errors.append(f"insufficient_evidence_codes: entry {p!r} is not construct=CODE")
            continue
        c, code = (x.strip() for x in p.split("="))
        if c not in CONSTRUCTS:
            errors.append(f"insufficient_evidence_codes: unknown construct {c!r} in {p!r}")
            continue
        if code not in CODES:
            errors.append(f"insufficient_evidence_codes: unknown code {code!r} for {c} (allowed {CODES})")
            continue
        if c in out:
            errors.append(f"insufficient_evidence_codes: construct {c} listed more than once")
            continue
        out[c] = code
    return out, errors


def norm_text(s) -> str:
    return re.sub(r"\s+", " ", "" if s is None else str(s)).strip()


def cell_text(v) -> str:
    if v is None:
        return ""
    return str(v)


# ----------------------------------------------------------------------------------- files
def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def write_bytes_exclusive(path, data: bytes) -> str:
    """Create `path` with O_CREAT|O_EXCL (never overwrites); returns the SHA-256 of what was written."""
    path = Path(path)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags, 0o644)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    if sha256_file(path) != sha256_bytes(data):
        raise RuntimeError(f"written file {path} does not match the intended bytes")
    return sha256_bytes(data)


def write_text_exclusive(path, text: str) -> str:
    return write_bytes_exclusive(path, text.encode("utf-8"))


def csv_bytes(header, rows) -> bytes:
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(["" if x is None else x for x in r])
    return buf.getvalue().encode("utf-8")


def write_csv_exclusive(path, header, rows) -> str:
    return write_bytes_exclusive(path, csv_bytes(header, rows))


def write_json_exclusive(path, obj) -> str:
    return write_text_exclusive(path, json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n")


def mkdir_new(path) -> Path:
    """Create a NEW directory (parents allowed); refuse if it already exists."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"output directory already exists (refusing to overwrite): {path}")
    path.mkdir(parents=True, exist_ok=False)
    return path


def read_csv_header(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return next(csv.reader(fh), [])


def read_csv_rows(path):
    """Read a CSV as list of dicts with all values as str (no NA conversion)."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rd = csv.DictReader(fh)
        rows = list(rd)
        return rd.fieldnames or [], rows


def check_template_header(path, expected, what):
    hdr = read_csv_header(path)
    if hdr != expected:
        raise SystemExit(f"REFUSING: {what} template header {hdr} differs from the columns this tool implements "
                         f"{expected}; the tool must be revised before use")
    return hdr


class Refusal(Exception):
    """A documented refusal: the tool stops without writing outputs."""


# ----------------------------------------------------------------------------------- Krippendorff's alpha
def unit_contributions(units, cats):
    """units: list of lists of category values (missing removed). Returns (C, n_pairable) where C has shape
    (U, K, K): the contribution of each PAIRABLE unit (m_u >= 2) to the coincidence matrix,
    o_ck += (n_uc * n_uk - [c==k] n_uc) / (m_u - 1)  (Krippendorff 2011, section E)."""
    idx = {c: i for i, c in enumerate(cats)}
    K = len(cats)
    mats = []
    for vals in units:
        if len(vals) < 2:
            continue
        n = np.zeros(K)
        for v in vals:
            n[idx[v]] += 1
        mats.append((np.outer(n, n) - np.diag(n)) / (len(vals) - 1))
    if not mats:
        return np.zeros((0, K, K)), 0
    return np.stack(mats), len(mats)


def _delta_matrix(metric, cats, nc):
    """Squared difference matrix. For ordinal it depends on the marginals nc (shape (..., K))."""
    cats = np.asarray(cats, dtype=float)
    K = len(cats)
    if metric == "nominal":
        return 1.0 - np.eye(K)
    if metric == "interval":
        return (cats[:, None] - cats[None, :]) ** 2
    if metric == "ratio":
        s = cats[:, None] + cats[None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            d = np.where(s != 0, ((cats[:, None] - cats[None, :]) / s) ** 2, 0.0)
        return d
    if metric == "ordinal":
        cum = np.cumsum(nc, axis=-1)
        lo = np.minimum(np.arange(K)[:, None], np.arange(K)[None, :])
        hi = np.maximum(np.arange(K)[:, None], np.arange(K)[None, :])
        prev = np.where(lo > 0, np.take(cum, np.maximum(lo - 1, 0), axis=-1), 0.0)
        between = np.take(cum, hi, axis=-1) - prev                       # sum_{g=lo..hi} n_g
        half = (nc[..., :, None] + nc[..., None, :]) / 2.0
        d = (between - half) ** 2
        return d * (1.0 - np.eye(K))
    raise ValueError(f"unknown metric {metric}")


def alpha_from_o(o, cats, metric):
    """alpha from coincidence matrix/matrices o (shape (K,K) or (B,K,K)); nan where undefined."""
    o = np.asarray(o, dtype=float)
    single = o.ndim == 2
    if single:
        o = o[None]
    nc = o.sum(axis=2)
    n = nc.sum(axis=1)
    d = _delta_matrix(metric, cats, nc)
    if d.ndim == 2:
        d = np.broadcast_to(d, o.shape)
    Do = (o * d).sum(axis=(1, 2))
    De = (nc[:, :, None] * nc[:, None, :] * d).sum(axis=(1, 2))
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where((De > 0) & (n > 1), 1.0 - (n - 1) * Do / De, np.nan)
    a = np.where((nc > 0).sum(axis=1) >= 2, a, np.nan)                  # no variation: undefined
    return float(a[0]) if single else a


def kalpha(units, cats, metric):
    C, npair = unit_contributions(units, cats)
    if npair == 0:
        return float("nan")
    return alpha_from_o(C.sum(axis=0), cats, metric)


def kalpha_pairwise(units, metric):
    """Independent pure-Python cross-check (pairable-values formulation, Krippendorff 2011 section E)."""
    pair = [v for v in units if len(v) >= 2]
    allv = [x for v in pair for x in v]
    n = len(allv)
    vals = sorted(set(allv))
    if n < 2 or len(vals) < 2:
        return float("nan")
    marg = {c: allv.count(c) for c in vals}

    def d2(c, k):
        if c == k:
            return 0.0
        if metric == "nominal":
            return 1.0
        if metric == "interval":
            return float(c - k) ** 2
        if metric == "ratio":
            return ((c - k) / (c + k)) ** 2 if c + k else 0.0
        lo, hi = min(c, k), max(c, k)
        return (sum(marg[g] for g in vals if lo <= g <= hi) - (marg[c] + marg[k]) / 2.0) ** 2

    num = sum(sum(d2(v[i], v[j]) for i in range(len(v)) for j in range(len(v)) if i != j) / (len(v) - 1)
              for v in pair)
    den = sum(d2(a, b) for a in allv for b in allv) / (n - 1)
    return 1.0 - num / den if den > 0 else float("nan")


def bootstrap_alpha(units, cats, metric, n_boot, seed, level=0.95, chunk=2000):
    """Percentile bootstrap over PAIRABLE units (resampled with replacement, numpy PCG64 with `seed`).

    Returns dict(lo, hi, valid, n_boot, seed). Resamples where alpha is undefined (no variation) are dropped
    and counted. Percentile indices: lo = sorted[int(0.025*valid)], hi = sorted[min(valid-1,
    int(0.975*valid))] (same convention as scripts/phase2_v1_runC_krippendorff_alpha.py)."""
    C, U = unit_contributions(units, cats)
    if U == 0 or n_boot <= 0:
        return {"lo": float("nan"), "hi": float("nan"), "valid": 0, "n_boot": n_boot, "seed": seed}
    rng = np.random.default_rng(seed)
    K = len(cats)
    flat = C.reshape(U, K * K)
    est = []
    done = 0
    while done < n_boot:
        b = min(chunk, n_boot - done)
        idx = rng.integers(0, U, size=(b, U))
        counts = np.zeros((b, U))
        np.add.at(counts, (np.repeat(np.arange(b), U), idx.ravel()), 1.0)
        o = (counts @ flat).reshape(b, K, K)
        est.append(alpha_from_o(o, cats, metric))
        done += b
    est = np.concatenate(est)
    est = np.sort(est[~np.isnan(est)])
    v = len(est)
    if v == 0:
        return {"lo": float("nan"), "hi": float("nan"), "valid": 0, "n_boot": n_boot, "seed": seed}
    lo = float(est[int((1 - level) / 2 * v)])
    hi = float(est[min(v - 1, int((1 + level) / 2 * v))])
    return {"lo": lo, "hi": hi, "valid": v, "n_boot": n_boot, "seed": seed}


def rule_a2(point, ci_lo):
    """Rule A2 (Part B §5.1): pass iff point >= 0.800 and CI lower >= 0.667; undefined values fail."""
    if point is None or ci_lo is None or math.isnan(point) or math.isnan(ci_lo):
        return "FAIL (alpha or CI not estimable)"
    return "PASS" if (point >= A2_POINT and ci_lo >= A2_CI_LOWER) else "FAIL"


def fmt(x, nd=4):
    if x is None:
        return ""
    if isinstance(x, float) and math.isnan(x):
        return "nan"
    return f"{x:.{nd}f}" if isinstance(x, float) else str(x)


if __name__ == "__main__":
    import sys
    print(__doc__)
    print("This module is a library for the *_draft05.py tools; it has no command line of its own.")
    sys.exit(0)
