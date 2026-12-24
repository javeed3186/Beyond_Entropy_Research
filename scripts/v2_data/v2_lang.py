"""Beyond Entropy V2 — language identification as a QC FLAG (Phase 1A foundation, 2026-11-24).

Why a separate module: it is the only data-layer module with a third-party dependency (langdetect), so isolating it
keeps every other module standard-library-only and lets the detector be swapped without touching the rest.

Policy (QC protocol §9, researcher instruction 2026-11-24):
  * this module NEVER excludes or drops anything; it returns a record for every input, including empty text;
  * the record carries the detected language, its probability, detector name/version, a QC status and a reason;
  * any non-OK status is a HOLD for human review — exclusion (LANG_NON_ENGLISH) is a separate, logged human/rule
    decision made later, never here;
  * the confidence threshold is a CALLER-SUPPLIED parameter with no default: τ_lang is not frozen yet.

QC statuses:
  LANG_OK                 detected == target and probability >= min_prob
  HOLD_LANG_UNCERTAIN     probability < min_prob, too little text, or detector error
  HOLD_LANG_NON_TARGET    confident detection of a language other than the target
Reason codes: only the QC protocol §16 "Language" codes — LANG_UNCERTAIN and LANG_NON_ENGLISH (a *proposed* reason;
the record is a HOLD, not an exclusion). Why the text is uncertain goes in `lang_hold_detail`:
TOO_SHORT | DETECTOR_ERROR | LOW_PROBABILITY (a descriptive field, not a reason code).
"""
from __future__ import annotations

from importlib import metadata

DETECTOR_NAME = "langdetect"
SEED = 0  # langdetect is non-deterministic without a fixed seed

try:
    from langdetect import DetectorFactory, detect_langs
    from langdetect.lang_detect_exception import LangDetectException
    DetectorFactory.seed = SEED
    DETECTOR_VERSION = metadata.version("langdetect")
except ImportError:  # pragma: no cover - only outside .venv-v2
    detect_langs = None
    LangDetectException = Exception
    DETECTOR_VERSION = None


def detect_language(text, *, min_prob: float, min_chars: int, target: str = "en") -> dict:
    """Return a QC record for one text. Never raises for bad text; never excludes."""
    if min_prob is None or min_chars is None:
        raise ValueError("min_prob and min_chars must be supplied explicitly (thresholds are not frozen)")
    if not 0.0 <= float(min_prob) <= 1.0:
        raise ValueError("min_prob must be in [0, 1]")
    if detect_langs is None:
        raise RuntimeError("langdetect is not installed; run with .venv-v2")
    rec = {
        "lang_detected": "",
        "lang_prob": "",
        "lang_detector": DETECTOR_NAME,
        "lang_detector_version": DETECTOR_VERSION,
        "lang_seed": SEED,
        "lang_target": target,
        "lang_min_prob": float(min_prob),
        "lang_min_chars": int(min_chars),
        "lang_qc_status": "",
        "lang_hold_reason": "",
        "lang_hold_detail": "",
        "n_chars": len(text or ""),
    }
    body = (text or "").strip()
    if len(body) < int(min_chars):
        rec.update(lang_qc_status="HOLD_LANG_UNCERTAIN", lang_hold_reason="LANG_UNCERTAIN", lang_hold_detail="TOO_SHORT")
        return rec
    try:
        DetectorFactory.seed = SEED
        candidates = detect_langs(body)
    except LangDetectException:
        rec.update(lang_qc_status="HOLD_LANG_UNCERTAIN", lang_hold_reason="LANG_UNCERTAIN", lang_hold_detail="DETECTOR_ERROR")
        return rec
    top = candidates[0]
    rec["lang_detected"] = top.lang
    rec["lang_prob"] = round(float(top.prob), 6)
    if top.prob < float(min_prob):
        rec.update(lang_qc_status="HOLD_LANG_UNCERTAIN", lang_hold_reason="LANG_UNCERTAIN",
                   lang_hold_detail="LOW_PROBABILITY")
    elif top.lang != target:
        rec.update(lang_qc_status="HOLD_LANG_NON_TARGET", lang_hold_reason="LANG_NON_ENGLISH")
    else:
        rec["lang_qc_status"] = "LANG_OK"
    return rec


def detect_many(items, *, min_prob: float, min_chars: int, target: str = "en") -> list[dict]:
    """items: iterable of (item_id, text). Returns one record per input, in order — none dropped."""
    out = []
    for item_id, text in items:
        r = detect_language(text, min_prob=min_prob, min_chars=min_chars, target=target)
        r = {"item_id": item_id, **r}
        out.append(r)
    return out
