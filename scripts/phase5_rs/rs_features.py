"""Phase 5 — Reason Score (RS) feature-only prototype v1 (library). Implements exactly
reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md (SHA-256 in reports/phase5/RS_SPEC_v1.sha256).
FEATURE-ONLY PROTOTYPE — NOT A SCORE, NOT VALIDATED. No labels are read; no aggregate is computed."""
from __future__ import annotations

import re

SPEC_SHA256 = "03c2df70650469718b2a765eddf292fadf739c3ba0c02826c297b3f897b4cc44"
STATUS = "FEATURE-ONLY PROTOTYPE — NOT A SCORE, NOT VALIDATED (surface indicators; not reasoning quality)"

ATTRIBUTION = ["said", "says", "say", "told", "tells", "according to", "reported", "reports", "stated", "states",
               "announced", "confirmed", "added", "explained", "noted", "wrote", "claimed", "claims", "argued", "warned",
               "insisted"]
HEDGES = ["may", "might", "could", "possibly", "reportedly", "allegedly", "appears", "appear", "suggests", "likely", "unclear"]
CAUSAL = ["because", "due to", "as a result", "caused by", "leads to", "led to", "resulting in"]
CONTRASTIVE = ["however", "although", "though", "whereas", "nevertheless", "nonetheless", "on the other hand", "but"]
INFERENTIAL = ["therefore", "thus", "hence", "consequently", "accordingly"]

_WORD = re.compile(r"\b[\w'’-]+\b", re.UNICODE)
_SENT = re.compile(r"(?<=[.!?])\s+")
_QUOTE = re.compile(r'"([^"]{3,}?)"|“([^”]{3,}?)”', re.S)
FEATURES = ["n_words", "n_sentences", "mean_words_per_sentence", "attribution_verbs_per_1k_words",
            "according_to_per_1k_words", "quoted_spans_per_1k_words", "attributed_sentence_share",
            "named_attribution_sentence_share", "numeric_sentence_share", "hedged_sentence_share",
            "causal_connectives_per_1k_words", "contrastive_connectives_per_1k_words", "inferential_connectives_per_1k_words"]
GROUPS = {"structure": FEATURES[:3], "A_source_attribution": FEATURES[3:8], "B_claim_proxies": FEATURES[8:10],
          "C_connectives": FEATURES[10:]}


class RSError(Exception):
    """Documented refusal (invalid input)."""


def _pattern(terms):
    alts = "|".join(re.escape(t).replace(r"\ ", r"\s+") for t in sorted(terms, key=len, reverse=True))
    return re.compile(r"(?<![\w'’-])(?:" + alts + r")(?![\w'’-])", re.IGNORECASE)


P_ATTR, P_ACC, P_HEDGE = _pattern(ATTRIBUTION), _pattern(["according to"]), _pattern(HEDGES)
P_CAUSAL, P_CONTR, P_INFER = _pattern(CAUSAL), _pattern(CONTRASTIVE), _pattern(INFERENTIAL)


def check_body(body):
    if not isinstance(body, str):
        raise RSError("body must be a string")
    if not body.strip():
        raise RSError("empty body")


def sentences(body: str) -> list:
    text = re.sub(r"\s+", " ", body).strip()
    return [s for s in _SENT.split(text) if s.strip()]


def words(text: str) -> list:
    return _WORD.findall(text)


def _named_in_sentence(s: str) -> bool:
    ws = words(s)
    return any(w[:1].isupper() for w in ws[1:])          # a capitalised word that is not the first word (proxy)


def structure(body: str) -> dict:
    check_body(body)
    w, s = words(body), sentences(body)
    return {"n_words": len(w), "n_sentences": len(s), "mean_words_per_sentence": len(w) / len(s) if s else 0.0}


def source_attribution(body: str) -> dict:
    check_body(body)
    nw = max(1, len(words(body))); ss = sentences(body); ns = max(1, len(ss))
    attributed = [s for s in ss if P_ATTR.search(s)]
    return {"attribution_verbs_per_1k_words": 1000 * len(P_ATTR.findall(body)) / nw,
            "according_to_per_1k_words": 1000 * len(P_ACC.findall(body)) / nw,
            "quoted_spans_per_1k_words": 1000 * len(_QUOTE.findall(body)) / nw,
            "attributed_sentence_share": len(attributed) / ns,
            "named_attribution_sentence_share": sum(1 for s in attributed if _named_in_sentence(s)) / ns}


def claim_proxies(body: str) -> dict:
    check_body(body)
    ss = sentences(body); ns = max(1, len(ss))
    return {"numeric_sentence_share": sum(1 for s in ss if re.search(r"\d", s)) / ns,
            "hedged_sentence_share": sum(1 for s in ss if P_HEDGE.search(s)) / ns}


def connectives(body: str) -> dict:
    check_body(body)
    nw = max(1, len(words(body)))
    return {"causal_connectives_per_1k_words": 1000 * len(P_CAUSAL.findall(body)) / nw,
            "contrastive_connectives_per_1k_words": 1000 * len(P_CONTR.findall(body)) / nw,
            "inferential_connectives_per_1k_words": 1000 * len(P_INFER.findall(body)) / nw}


def rs_features(body: str) -> dict:
    """All RS features for one body. No aggregate score."""
    out = {**structure(body), **source_attribution(body), **claim_proxies(body), **connectives(body)}
    assert list(out) == FEATURES
    return out


def aggregate(*_a, **_k):
    """No aggregate RS score exists (feature-only prototype, researcher decision 2026-11-22/23)."""
    raise RSError("no aggregate RS score: feature-only prototype")
