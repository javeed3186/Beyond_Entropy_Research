# WP1 — ABS Conceptual Framework (Phase 4 v1, 2026-11-22)

**Status: documented; construct validity NOT established.** Researcher decisions of 2026-11-22: P4-01 exploratory use
of AI-assisted labels; **components only, no composite**; v0 constructs; 9-event pool.

## 1. Construct definition
**ABS = Attention-Bias Score** (official name, researcher decision 2026-11-23, ledger P4-NAME-01; the README's
"reliability-related score" and the "Automated Beyond-Entropy Scoring System" expansion are superseded).
ABS is treated here as a **set of separate presentation-level indicators of attention-oriented news presentation**.
It is **not** a single score.

## 2. Theoretical foundation (only what the project documents support)
From the Recovery Research Design §B–C (sources cited there, not re-verified here):
- Sensationalism as observable presentation devices, separable from content (Grabe et al., 2001).
- Framing functions (Entman, 1993); the design rates "framing intensity" (the v0 F construct) as **weakly grounded**.
- Headline incongruity as an established construct (Yoon et al., 2019).
- The design gives **no theory for combining** S, F and D into one score ("an aggregate score needs a theory of why the
  parts combine, and none exists"). This is why no composite is built.
- No project document supplies a theory linking surface formatting to engagement; component C4 is therefore defined
  as presentation formatting only.

## 3. Scope, users, unit
- Scope: English online news articles (headline + body) of the existing GDELT-collected corpus, 9 events.
- Intended users: the researcher, for exploratory analysis only. Not for publication-grade measurement.
- Unit of analysis: the **input group** (identical normalised headline + body; `reconcile_phase4_labels.py`).
- Score type: **descriptive / predictive of AI-assisted labels**. Not evaluative of article quality, not veracity.

## 4. Components

| | C1 Sensationalism | C2 Framing intensity | C3 Headline–body alignment | C4 Presentation formatting |
|---|---|---|---|---|
| Theoretical construct | attention-intensifying presentation devices | strength of framing (v0; **withdrawn** in draft-0.5) | whether the headline is supported by the body | surface typographic/urgency devices |
| Operational definition | predicted v0 S (0–4) from text | predicted v0 F (0–4) from text | (a) lexical and SBERT cosine headline vs lead/body; (b) predicted v0 D (0–4) | counts/ratios of caps, `!`, `?`, repeated punctuation, urgency terms, emoji |
| Inputs | headline + body | headline + body | headline + body | headline + body |
| Output scale | ordinal 0–4 | ordinal 0–4 | (a) similarity 0–1 (misalignment proxy = 1 − cosine); (b) ordinal 0–4 | native counts / rates; device count 0–6 |
| Direction | higher = more sensational | higher = stronger framing | (a) lower similarity = proxy for misalignment; (b) higher = more misaligned | higher = more devices |
| Missing data | refuses empty headline/body; no imputation | same | same | same |
| Target labels | v0 AI-assisted (P4-01) | v0 AI-assisted | v0 AI-assisted (for evaluation only of (a)) | none (label-free) |
| Main validity risks | labels not human-validated; event/topic shortcut | construct withdrawn; event shortcut | similarity ≠ distortion ≠ truth; 85 % D = 0 | acronyms inflate caps; device counts rare; not engagement |
| Evidence supports implementation? | weakly (above-baseline in CV, fails across events) | weakly (same pattern) | **no** for the proxy (AUC ≈ 0.5); weak for the classifier | features computable; association with S negligible |

## 5. What ABS does NOT measure
Truth or factual accuracy; reasoning quality (RS, out of scope); engagement (no engagement data exist); author intent;
audience effects; the draft-0.5 constructs (S_head/S_body, F1–F5, D 0–2).

## 6. Construct-validity threats
1. All supervised targets are AI-assisted labels with no human reliability; identical texts received different labels
   (4 S input groups excluded for conflicting labels, e.g. 13 identical copies labelled 0, 1 and 2).
2. Event/topic shortcut: performance collapses on held-out events (WP6).
3. F "intensity" construct is withdrawn by the project's own codebook decision (DP-F1).
4. C3 similarity proxy conflates lexical/semantic overlap with alignment.
5. C4 surface features are rare in this mainstream-news corpus and include acronyms.
