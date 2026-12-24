# Paired S Model Comparison

Both models evaluated on exactly the same 131 eligible input groups.

## Original model on common 131 groups
- accuracy: 0.5496
- macro_f1: 0.3293
- weighted_f1: 0.5531

## Eligible model on common 131 groups
- accuracy: 0.5344
- macro_f1: 0.3228
- weighted_f1: 0.5399

## Paired correctness comparison
comparison
both_correct             69
both_wrong               58
original_only_correct     3
eligible_only_correct     1

- Predictions changed: 4 of 131

## Original confusion matrix
[[22 16  6  0  0]
 [ 1 37 17  0  0]
 [ 0 14 13  0  0]
 [ 0  1  4  0  0]
 [ 0  0  0  0  0]]

## Eligible confusion matrix
[[21 16  7  0  0]
 [ 1 35 19  0  0]
 [ 0 13 14  0  0]
 [ 0  1  4  0  0]
 [ 0  0  0  0  0]]

## Interpretation
This is a paired descriptive comparison, not an independent statistical test.
The original model was trained on its original 137-group allocation.
The eligible model was trained on the 131-group retained subset.
Both predictions are out-of-fold predictions on the same retained groups.