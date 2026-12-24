"""Beyond Entropy V2 — URL canonicalisation and stable identifiers (Phase 1A foundation, 2026-11-24).

Why this is a separate module: every other layer (registry, dedup, manifests) keys on these IDs, so the rules
must live in exactly one place, be versioned, and be importable without pulling in any third-party package.

Standard library only.

Rules implemented (URLCANON_RULES_VERSION):
  1. strip surrounding whitespace; reject empty / non-http(s) URLs (ValueError)
  2. scheme: http and https are treated as the same resource -> canonical scheme is https
  3. host: lower-case, strip trailing dot, strip leading "www."; drop default ports (:80, :443)
  4. path: empty -> "/"; trailing slash removed except for the root; percent-encoding case normalised
  5. query: tracking parameters removed (TRACKING_PARAMS + any "utm_*"); remaining pairs sorted; blank values kept
  6. fragment: removed
Redirect resolution and AMP -> rel=canonical (architecture §F.1) need network/HTML and are applied upstream by the
retrieval step, which passes the resolved URL here. They are NOT done in this module.

IDs (unchanged V1 definitions are reused where V1 had one, for comparability):
  article_id        = "A"  + sha256(url_canonical)[:16]
  content_cluster_id= "C_" + sha256(normalize(body))[:16]                     (V1 rule, reconcile_phase4_labels.py)
  input_group_id    = "I_" + sha256(normalize(title) + "\n" + normalize(body))[:16]   (V1 rule)
"""
from __future__ import annotations

import hashlib
import re
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit

URLCANON_RULES_VERSION = "URLCANON-v0.1-2026-11-24"

# Versioned list. Adding a parameter here is a rules-version change.
TRACKING_PARAMS = frozenset({
    "fbclid", "gclid", "dclid", "msclkid", "yclid", "mc_cid", "mc_eid", "igshid",
    "_ga", "_gl", "ocid", "cmpid", "ito", "smid", "smtyp", "at_medium", "at_campaign",
})

_WS = re.compile(r"\s+")
_PCT = re.compile(r"%[0-9a-fA-F]{2}")


def normalize(value) -> str:
    """V1 text normalisation (identical to scripts/reconcile_phase4_labels.py)."""
    return _WS.sub(" ", str(value).lower()).strip()


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _is_tracking(key: str) -> bool:
    k = key.lower()
    return k.startswith("utm_") or k in TRACKING_PARAMS


def _norm_pct(path: str) -> str:
    # Upper-case percent escapes and decode unreserved characters, then re-quote consistently.
    return quote(unquote(path), safe="/:@!$&'()*+,;=-._~")


def canonicalize_url(url: str) -> str:
    if url is None:
        raise ValueError("url is None")
    raw = str(url).strip()
    if not raw:
        raise ValueError("empty url")
    parts = urlsplit(raw)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https"):
        raise ValueError(f"unsupported scheme: {scheme!r}")
    host = (parts.hostname or "").rstrip(".")
    if not host:
        raise ValueError("url has no host")
    if host.startswith("www."):
        host = host[4:]
    port = parts.port
    netloc = host if port in (None, 80, 443) else f"{host}:{port}"
    path = _norm_pct(parts.path or "/")
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/") or "/"
    pairs = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not _is_tracking(k)]
    pairs.sort()
    query = urlencode(pairs, doseq=False)
    return urlunsplit(("https", netloc, path, query, ""))


def article_id(url: str) -> str:
    """Stable article ID from the canonical form of `url`."""
    return "A" + sha256_hex(canonicalize_url(url))[:16]


def content_cluster_id(body: str) -> str:
    return "C_" + sha256_hex(normalize(body))[:16]


def input_group_id(title: str, body: str) -> str:
    return "I_" + sha256_hex(normalize(title) + "\n" + normalize(body))[:16]


def domain_of(url: str) -> str:
    """Host of the canonical URL (www. stripped)."""
    return urlsplit(canonicalize_url(url)).hostname or ""


def detect_id_collisions(urls):
    """Return {article_id: sorted distinct canonical URLs} for IDs shared by >1 distinct canonical URL.

    With a 64-bit prefix a collision is astronomically unlikely at pilot scale, but the architecture requires it
    to be logged, not assumed away.
    """
    seen: dict[str, set[str]] = {}
    for u in urls:
        c = canonicalize_url(u)
        seen.setdefault("A" + sha256_hex(c)[:16], set()).add(c)
    return {k: sorted(v) for k, v in seen.items() if len(v) > 1}
