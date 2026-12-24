"""Phase 4 ABS v1 components (library). Every component is independently callable; there is NO composite.

C1 Sensationalism (S, v0 0-4)      supervised text classifier on AI-assisted labels — EXPERIMENTAL, NOT VALIDATED
C2 Framing intensity (F, v0 0-4)   supervised text classifier on AI-assisted labels — EXPERIMENTAL, NOT VALIDATED;
                                   construct withdrawn in codebook draft-0.5 (DP-F1)
C3 Headline-body alignment         label-free lexical similarity proxy (+ optional SBERT cosine, see comp_d_sbert.py)
                                   and a supervised D classifier — measures SIMILARITY, not distortion or truth
C4 Presentation formatting         label-free surface features of the text — NOT engagement (no engagement data exist)
"""
from __future__ import annotations

import re
import unicodedata

import numpy as np
import pandas as pd

from abs_common import ABSError, LABELS, SEED, cluster_folds, metrics

# ---------------------------------------------------------------------------------------------- input validation
def _check_text(headline, body):
    if not isinstance(headline, str) or not isinstance(body, str):
        raise ABSError("headline and body must be strings")
    if not headline.strip():
        raise ABSError("empty headline")
    if not body.strip():
        raise ABSError("empty body")


# ---------------------------------------------------------------------------------------------- C1 / C2 / C3-supervised
class TextClassifier:
    """TF-IDF (word 1-2 grams, min_df=2, sublinear tf, max 20,000 features) + multinomial logistic regression
    (C=1.0, class_weight='balanced'). Hyperparameters are fixed a priori (same family as the 19 Nov S baseline);
    they are not tuned on any test fold."""

    def __init__(self, seed=SEED):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        self.model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=20000, lowercase=True),
            LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000, random_state=seed))

    @staticmethod
    def text(headline, body):
        return headline + "\n" + body

    def fit(self, headlines, bodies, y):
        if len(set(y)) < 2:
            raise ABSError("need at least two classes to fit")
        self.model.fit([self.text(h, b) for h, b in zip(headlines, bodies)], list(y))
        return self

    def predict(self, headlines, bodies):
        for h, b in zip(headlines, bodies):
            _check_text(h, b)
        return np.asarray(self.model.predict([self.text(h, b) for h, b in zip(headlines, bodies)]), dtype=int)


def majority_baseline(y_train, n):
    vals, cnt = np.unique(np.asarray(y_train), return_counts=True)
    return np.full(n, int(vals[np.argmax(cnt)]))


def evaluate_supervised(units: pd.DataFrame, k=5, seed=SEED, min_event_units=20):
    """Out-of-fold predictions with content-cluster-grouped k-fold CV, a majority baseline per fold, and a
    leave-one-event-out (LOEO) check for events with >= min_event_units single-event units."""
    folds = cluster_folds(units["content_cluster_id"], k=k, seed=seed)
    oof, base = np.full(len(units), -1), np.full(len(units), -1)
    for f in range(k):
        tr, te = folds != f, folds == f
        m = TextClassifier(seed).fit(units.headline[tr], units.body[tr], units.label[tr])
        oof[te] = m.predict(units.headline[te], units.body[te])
        base[te] = majority_baseline(units.label[tr], te.sum())
    loeo = []
    single = ~units.event_id.str.contains(";")
    for e in sorted(units.loc[single, "event_id"].unique()):
        te = (units.event_id == e).to_numpy()
        if te.sum() < min_event_units:
            continue
        tr = ~te & single.to_numpy()
        if set(units.content_cluster_id[te]) & set(units.content_cluster_id[tr]):
            raise ABSError(f"LOEO leakage: event {e} shares content clusters with training events")
        m = TextClassifier(seed).fit(units.headline[tr], units.body[tr], units.label[tr])
        p = m.predict(units.headline[te], units.body[te])
        mm = metrics(units.label[te], p)
        loeo.append({"held_out_event": e, "n": int(te.sum()), "accuracy": mm["accuracy"],
                     "macro_f1_present_classes": mm["macro_f1_present_classes"], "qwk": mm["quadratic_weighted_kappa"],
                     "majority_baseline_accuracy": float(np.mean(majority_baseline(units.label[tr], te.sum()) == units.label[te]))})
    return folds, oof, base, pd.DataFrame(loeo)


# ---------------------------------------------------------------------------------------------- C3 alignment proxy
_SENT = re.compile(r"(?<=[.!?])\s+")


def lead_text(body: str, n_sentences=3) -> str:
    """First n sentences of the body (naive splitter); falls back to the first 600 characters."""
    parts = [p for p in _SENT.split(body.strip()) if p.strip()]
    lead = " ".join(parts[:n_sentences]) if parts else ""
    return lead if lead.strip() else body[:600]


class LexicalAlignment:
    """Headline-body cosine similarity of TF-IDF vectors (word unigrams+bigrams, English stop words removed).
    The vectoriser is fitted label-free on headlines and bodies of the corpus. Output in [0, 1]; the misalignment
    PROXY is 1 - cosine. This is lexical overlap, not semantic equivalence, not distortion and not factual truth."""

    def __init__(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True, min_df=1)

    def fit(self, headlines, bodies):
        self.vec.fit(list(headlines) + list(bodies))
        return self

    def score(self, headlines, bodies) -> pd.DataFrame:
        from sklearn.metrics.pairwise import cosine_similarity
        rows = []
        for h, b in zip(headlines, bodies):
            _check_text(h, b)
            H = self.vec.transform([h]); L = self.vec.transform([lead_text(b)]); B = self.vec.transform([b])
            clip = lambda v: float(min(1.0, max(0.0, v)))           # floating-point rounding can give 1+1e-16
            cl, cb = clip(cosine_similarity(H, L)[0, 0]), clip(cosine_similarity(H, B)[0, 0])
            rows.append({"cos_headline_lead": cl, "cos_headline_body": cb, "misalignment_proxy_lead": 1 - cl,
                         "headline_has_vocabulary": bool(H.nnz)})
        return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------- C4 formatting
URGENCY = ["breaking", "just in", "live", "update", "updates", "watch", "developing", "alert", "exclusive",
           "shocking", "you won't believe", "must see", "urgent"]
_EMOJI_CATS = {"So"}


def _emoji_count(s):
    return sum(1 for ch in s if unicodedata.category(ch) in _EMOJI_CATS and ord(ch) > 0x2000)


def formatting_features(headline: str, body: str) -> dict:
    """Observable surface features of presentation (codebook draft-0.5 Part A §3 lists typographic emphasis and
    urgency markers as devices). These are NOT engagement measures. All-caps words of 4+ letters include
    acronyms (e.g. NASA); no acronym list is applied, so this feature over-counts."""
    _check_text(headline, body)
    hw = re.findall(r"[A-Za-z][A-Za-z'\-]*", headline)
    letters = [c for c in headline if c.isalpha()]
    body_words = max(1, len(re.findall(r"\w+", body)))
    low = headline.lower()
    f = {
        "headline_words": len(hw),
        "headline_upper_letter_ratio": (sum(c.isupper() for c in letters) / len(letters)) if letters else 0.0,
        "headline_allcaps_words_4plus": sum(1 for w in hw if len(w) >= 4 and w.isupper()),
        "headline_exclamations": headline.count("!"),
        "headline_question": int("?" in headline),
        "headline_repeated_punct": len(re.findall(r"[!?]{2,}", headline)),
        "headline_urgency_terms": sum(1 for t in URGENCY if re.search(r"(?<![a-z])" + re.escape(t) + r"(?![a-z])", low)),
        "headline_emoji": _emoji_count(headline),
        "headline_digits": int(bool(re.search(r"\d", headline))),
        "body_exclamations_per_1k_words": 1000 * body.count("!") / body_words,
        "body_allcaps_words_4plus_per_1k": 1000 * sum(1 for w in re.findall(r"[A-Za-z]{4,}", body) if w.isupper()) / body_words,
        "body_emoji_per_1k_words": 1000 * _emoji_count(body) / body_words,
    }
    flags = ["headline_allcaps_words_4plus", "headline_exclamations", "headline_repeated_punct", "headline_urgency_terms",
             "headline_emoji", "headline_question"]
    f["headline_device_count"] = sum(1 for x in flags if f[x] > 0)       # transparent count, unweighted, NOT validated
    return f


# ---------------------------------------------------------------------------------------------- API (no composite)
def score_article(headline: str, body: str, fitted: dict) -> dict:
    """Score one article with each available component. `fitted` maps component name -> fitted object
    ('S' and 'F': TextClassifier, 'D_alignment': LexicalAlignment, 'D_classifier': TextClassifier). A missing
    component is reported as unavailable; nothing is imputed and no total score is produced."""
    _check_text(headline, body)
    out = {}
    for name in ("S", "F", "D_classifier"):
        out[name] = ({"value": int(fitted[name].predict([headline], [body])[0]), "scale": "v0 0-4",
                      "status": "EXPERIMENTAL — NOT VALIDATED"} if name in fitted else {"value": None, "status": "UNAVAILABLE"})
    out["D_alignment"] = ({**fitted["D_alignment"].score([headline], [body]).iloc[0].to_dict(),
                           "status": "EXPERIMENTAL — similarity proxy, not distortion"} if "D_alignment" in fitted
                          else {"status": "UNAVAILABLE"})
    out["formatting"] = {**formatting_features(headline, body), "status": "EXPERIMENTAL — presentation features, not engagement"}
    return out


def composite(*_args, **_kwargs):
    """No composite ABS exists. Researcher decision 2026-11-22: components only (Recovery Research Design §I)."""
    raise ABSError("composite ABS is not implemented: researcher decision 2026-11-22 (components only, no composite)")
