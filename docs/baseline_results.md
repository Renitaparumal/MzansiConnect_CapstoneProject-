# Phase 9 Baseline Results

**Data status:** The project CSV `data/raw/customers.csv` is absent from this checkout, so the values below come from the notebook's reproducible synthetic demonstration. They are not MzansiConnect project results and must be replaced by rerunning the notebook with the project data.

## Synthetic cross-validation on training data

Cross-validation: stratified 5-fold on the 60% training portion; values are mean ± population standard deviation.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| Dummy majority | 0.781 ± 0.002 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.500 ± 0.000 | 0.219 ± 0.002 |
| Logistic regression | 0.788 ± 0.003 | 0.658 ± 0.100 | 0.084 ± 0.020 | 0.147 ± 0.029 | 0.682 ± 0.018 | 0.429 ± 0.032 |

The machine-readable CV table is [phase9_baseline_cv.csv](../data/results/phase9_baseline_cv.csv).

## Synthetic validation and locked test

| Split | Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| Validation | Dummy majority | 0.783 | 0.000 | 0.000 | 0.000 | 0.500 | 0.218 |
| Validation | Logistic regression | 0.790 | 0.800 | 0.046 | 0.087 | 0.632 | 0.370 |
| Test (once) | Dummy majority | 0.780 | 0.000 | 0.000 | 0.000 | 0.500 | 0.220 |
| Test (once) | Logistic regression | 0.788 | 0.714 | 0.057 | 0.105 | 0.600 | 0.328 |

Machine-readable [validation](../data/results/phase9_baseline_validation.csv) and [test](../data/results/phase9_baseline_test_once.csv) tables are stored under `data/results/`.

## Interpretation

The dummy's roughly 78% accuracy is close to the majority-class prevalence and demonstrates why accuracy alone is misleading: precision, recall, and F1 for churn are all zero. The logistic baseline has lower recall than is useful for broad detection in this synthetic demonstration, despite slightly higher accuracy. At a default 0.5 threshold it will tend to miss many churners. Later work should compare threshold/campaign economics and capacity-oriented precision@K or recall@K before choosing the operating point.
