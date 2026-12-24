# Beyond Entropy: Reliability-Aware Sample Selection for Test-Time Fake News Detection

**Status as of 24 November 2026.** This is research in progress. The central hypotheses have not been tested.

## Research question

Can presentation-related signals help identify confidently incorrect model predictions that entropy-based uncertainty methods fail to detect?

It is studied in two stages:

1. **Diagnostic:** among predictions that entropy-based selection would accept, are human-measured presentation features associated with error?
2. **Interventional (only if stage 1 and proxy validation succeed):** does presentation-informed filtering improve test-time adaptation over entropy-only selection at matched retention?

## Constructs

- **Presentation:** sensationalism (headline and body), headline–body misalignment and framing.
- **ABS (Attention-Bias Score):** computational proxies for presentation, kept as a profile of separate components.
- **RS (Reasoning-and-Substantiation profile):** attribution, evidential support, epistemic qualification and explanatory structure. RS does not measure truth, credibility or reasoning quality.

## Current status

| Phase | V1 (pilot, frozen) | V2 |
|---|---|---|
| 1. Data | Complete, with limitations | Collection in progress |
| 2. Annotation and reliability | Run to calibration round 1; constructs not yet reliable | Codebook revision and pilot pending |
| 3. Statistical analysis | Exploratory, on AI-assisted labels | Pending |
| 4. ABS | Exploratory prototype, not validated | Redesign specified |
| 5. RS | Feature prototype, not validated | Redesign specified |
| 6. Hypothesis tests | Exploratory associations only | Not yet executable |

V1 labels are AI-assisted and researcher-approved. They are not independent human ground truth.

V2 has one human annotator, so it can assess stability over time but not inter-annotator reliability.

## Data

- **Scope:** English-language online news about 10 real-world events, each with a seven-day window. Social media and TV presentation are outside the current scope.
- **V1:** GDELT discovery, with retrieval caps that truncated several events. One event returned no records.
- **V2:** Media Cloud discovery, publisher pages for full text (respecting robots.txt), and a restricted Internet Archive fallback for technical failures, subject to a terms check. GDELT was dropped after persistent rate limiting.
- **Veracity benchmark:** not yet acquired.

## Repository layout

| Path | Contents |
|---|---|
| `event_list.csv` | Event register |
| `scripts/` | Collection, screening, analysis and report code |
| `phase2_v1/` | Annotation codebook and documentation |
| `Phase3_Analysis/` | Statistical analysis |
| `models/` | Model work |
| `reports/` | Reports, figures and summary tables |
| `env/` | Environment requirements |

## What is not included

This is a partial copy of the project. Article text, many datasets, annotation returns, review keys and model outputs are kept locally, so some scripts cannot be run from this repository alone.

## Setup (Windows PowerShell)

V2 collection uses Python 3.14.7 in its own environment:

```powershell
py -3.14 -m venv .venv-v2
.\.venv-v2\Scripts\Activate.ps1
python -m pip install -r env/v2_requirements.lock.txt
```

Media Cloud discovery also needs the `mediacloud` client (5.1.0) and your own API key. Never commit keys.

## Research integrity rules

- A rate-limited or failed request is not evidence of zero articles.
- Keep raw responses, original URLs, event IDs, query details and collection dates.
- Document any change to an event definition or query.
- AI output is not used as a label, pre-annotation or second rater in V2.
- Implemented, tested and validated are different states.

## Not yet demonstrated

- That the constructs can be measured reliably.
- That ABS or RS predicts model error.
- That entropy is insufficient on the planned benchmark.
- That reliability-aware selection improves test-time adaptation.

## Next steps

1. Finish V2 collection.
2. Run quality control, relevance screening and deduplication, then freeze the corpus.
3. Finalise the codebook and run the annotation pilot.
4. Audit benchmark licences, then run the diagnostic experiment.
