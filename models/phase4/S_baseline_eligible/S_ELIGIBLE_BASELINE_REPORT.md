# S Eligible-Only Baseline Evaluation

## Dataset
- Eligible input groups: 131
- Unique content clusters: 103
- Split: original three-fold content-cluster allocation
- Event-held-out: No
- Labels: researcher-accepted AI-assisted proposals

## Input-group metrics
- Accuracy: 0.5344
- Macro-F1: 0.3228
- Weighted-F1: 0.5399

## Cluster-level metrics
- Accuracy: 0.5049
- Macro-F1: 0.2709
- Weighted-F1: 0.4727

## Dummy baseline
- Accuracy: 0.3130
- Macro-F1: 0.1285
- Weighted-F1: 0.2538

## Input-group confusion matrix
Rows = actual class; columns = predicted class.
[[21 16  7  0  0]
 [ 1 35 19  0  0]
 [ 0 13 14  0  0]
 [ 0  1  4  0  0]
 [ 0  0  0  0  0]]

## Cluster-level confusion matrix
Rows = actual class; columns = predicted class.
[[ 5 15  7  0  0]
 [ 1 34 13  0  0]
 [ 0 12 13  0  0]
 [ 0  1  2  0  0]
 [ 0  0  0  0  0]]

## Input-group class metrics
 S_class  precision   recall       f1  support
       0   0.954545 0.477273 0.636364       44
       1   0.538462 0.636364 0.583333       55
       2   0.318182 0.518519 0.394366       27
       3   0.000000 0.000000 0.000000        5
       4   0.000000 0.000000 0.000000        0

## Cluster-level class metrics
 S_class  precision   recall       f1  support
       0   0.833333 0.185185 0.303030       27
       1   0.548387 0.708333 0.618182       48
       2   0.371429 0.520000 0.433333       25
       3   0.000000 0.000000 0.000000        3
       4   0.000000 0.000000 0.000000        0

## Fold metrics
 fold  train_groups  test_groups  train_clusters  test_clusters  accuracy  macro_f1  weighted_f1
    1            79           52              68             35  0.673077  0.379737     0.683774
    2            92           39              67             36  0.384615  0.174359     0.316897
    3            91           40              71             32  0.500000  0.249517     0.472977

## Limitations
- The folds are grouped by content cluster, not by event.
- S3 has very limited support; S4 has no examples.
- Labels are researcher-accepted AI-assisted proposals, not independent human gold labels.
- This evaluation is not directly interchangeable with the original 137-group evaluation.