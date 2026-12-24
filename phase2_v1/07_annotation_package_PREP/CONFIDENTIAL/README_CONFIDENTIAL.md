# CONFIDENTIAL — researcher only. Never send to annotators.

- **No calibration answer key exists yet.** Protocol §5 calibration is evaluated by inter-annotator agreement and
  discussion after each round, not against a key. Real anchor examples come only from designated training and
  calibration units scored by the researcher against the codebook (codebook Part B §4); use
  `ANCHOR_REFERENCE_SCORES_TEMPLATE.csv` once those units exist (after frame finalisation).
- **AI-assisted (v0) labels must never be used** as reference labels, anchors, keys, training targets or
  validation labels (RB-04). Do not copy them into any file in this folder.
- `ITEM_KEY_TEMPLATE.csv`: the per-round mapping from neutral item IDs to units and records (and the order seed).
  Keep it here; annotators see item IDs only (protocol §2).
- Adjudication records are stored separately from original annotations (protocol §9; `COORDINATOR/05_ADJUDICATION_LOG_TEMPLATE.csv`).
