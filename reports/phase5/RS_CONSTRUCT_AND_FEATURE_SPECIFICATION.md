# Phase 5 — Reason Score (RS): Construct Scope and Feature Specification (v1, fixed 2026-11-23)

Written and hashed **before** any RS feature was computed. Status: **feature-only prototype — not a score, not validated.**

## 5.1 Construct and scope
- **Source of the definition:** the researcher's 13 Nov 2026 roadmap, Phase 5 ("measure reasoning-related characteristics
  of a news article, rather than its attention-grabbing presentation"; feature groups: citation and source mentions,
  claims per sentence, logical connectives). No repository document defines RS (draft codebook: "Reason Score — planned,
  unresolved"; Recovery Research Design §I: "no definition, scale or annotation rule"). Supervisor approval of RS is
  outstanding.
- **What the features measure:** observable surface indicators in the article **body** that the roadmap associates with
  reasoning: attribution to sources, quotation, the presence of numbers, sentence structure, and explicit logical
  connectives.
- **What they do NOT measure:** reasoning quality, evidential support, correctness of claims, source credibility,
  argument validity, or truth. The roadmap itself states: "simply counting words such as 'therefore' or source mentions
  does not establish reasoning quality."
- **No aggregate RS score** is computed (no theory of combination, no labels, no target).
- **Unit:** the Phase 4 input group (identical normalised headline + body), all 548 eligible input groups; body text only.
- **Labels:** none are read. No S/F/D label, ABS output or event variable enters any feature.

## 5.2 Feature specification (fixed)
Tokenisation: words = `\b[\w'’-]+\b` (Unicode); sentences = split on `(?<=[.!?])\s+` after collapsing whitespace, empty
pieces dropped. All matching is case-insensitive with word boundaries. Rates are per 1,000 words (`_per_1k_words`) or
per sentence. Empty or non-string body → refusal (`RSError`); no imputation.

| Group | Feature | Definition |
|---|---|---|
| Structure | `n_words`, `n_sentences` | counts |
| Structure | `mean_words_per_sentence` | n_words / n_sentences |
| A Source & attribution | `attribution_verbs_per_1k_words` | occurrences of: said, says, say, told, tells, according to, reported, reports, stated, states, announced, confirmed, added, explained, noted, wrote, claimed, claims, argued, warned, insisted |
| A | `according_to_per_1k_words` | occurrences of "according to" |
| A | `quoted_spans_per_1k_words` | number of quoted spans: text between paired straight `"…"` or curly `“…”` double quotes, 3+ characters |
| A | `attributed_sentence_share` | share of sentences containing ≥ 1 attribution term from the list above |
| A | `named_attribution_sentence_share` | share of sentences containing an attribution term **and** a capitalised word that is not the sentence's first word (proxy for a named source; acronyms and place names also count — over-inclusive) |
| B Claim-related proxies | `numeric_sentence_share` | share of sentences containing a digit |
| B | `hedged_sentence_share` | share of sentences containing a hedge: may, might, could, possibly, reportedly, allegedly, appears, appear, suggests, likely, unclear |
| C Logical connectives | `causal_connectives_per_1k_words` | because, due to, as a result, caused by, leads to, led to, resulting in |
| C | `contrastive_connectives_per_1k_words` | however, although, though, whereas, nevertheless, nonetheless, on the other hand, but |
| C | `inferential_connectives_per_1k_words` | therefore, thus, hence, consequently, accordingly |

Excluded on purpose: "since" and "so" (also temporal / intensifier uses); hyperlinks (removed by text extraction).

**Not implementable with current resources ("claims per sentence" proper):** the roadmap's claim identification with
dependency parsing needs a claim definition, annotated claims and a parser; no parser is installed (spaCy, NLTK, Stanza
absent) and no claim annotation exists. Only the proxies in group B are computed and they are not claim counts.

## 5.3–5.5 Implementation, checks, outputs
Modular functions per group; unit and edge-case tests; deterministic. Internal checks (descriptive only): distribution
and zero share per feature, Spearman correlations among features (redundancy), descriptive summaries by event.

## Blocked (not part of this prototype)
5.6 RS codebook; 5.7 RS target labels; 5.8 scoring model and validation against held-out human labels.
