# S Sentence-Embedding Experiment

## Method
- Encoder: sentence-transformers/all-MiniLM-L6-v2
- Embedding dimensions: 384
- Article inputs: 131
- Total text chunks: 759
- Maximum verified chunk length: 165
- Encoder maximum sequence length: 256
- Article representation: token-count-weighted mean of chunk embeddings, L2 normalized
- Classifier: Logistic Regression, C=1.0, class_weight=balanced
- Evaluation: three-fold content-cluster grouped out-of-fold; not event-held-out
- Labels, source data, and fold assignments were not changed.

## Overall results
- Accuracy: 0.3511
- Macro-F1: 0.2515
- Weighted-F1: 0.3260
- MAE: 0.7634
- Within-one accuracy: 0.8931
- Quadratic weighted kappa: 0.2725

## Confusion matrix
Labels: S0, S1, S2, S3, S4.

[[5, 29, 9, 1, 0], [5, 27, 20, 3, 0], [0, 10, 14, 3, 0], [0, 1, 4, 0, 0], [0, 0, 0, 0, 0]]

## Predicted distribution
{'0': 10, '1': 67, '2': 47, '3': 7}

## Fold results
[
  {
    "fold": "1",
    "train_rows": 79,
    "test_rows": 52,
    "accuracy": 0.23076923076923078,
    "macro_f1": 0.20135100964490843,
    "weighted_f1": 0.21595036109358975
  },
  {
    "fold": "2",
    "train_rows": 92,
    "test_rows": 39,
    "accuracy": 0.41025641025641024,
    "macro_f1": 0.26711446448288556,
    "weighted_f1": 0.369987637194115
  },
  {
    "fold": "3",
    "train_rows": 91,
    "test_rows": 40,
    "accuracy": 0.45,
    "macro_f1": 0.3219167443305374,
    "weighted_f1": 0.45706741223982605
  }
]

## Limitations
- Accepted AI-assisted scores are not independently human-validated gold labels.
- Only five eligible S3 examples and no S4 examples are available.
- Evaluation is grouped by content cluster, not held out by event.
- This experiment does not establish construct validity or generalization to new events.
- The transformer is frozen and was not fine-tuned.
