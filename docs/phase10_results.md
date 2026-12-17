# Phase 10 — Synthetic Feature Engineering Results

**Data status:** project CSVs (`customers.csv`, `usage_monthly.csv`, and support tickets) are absent from this checkout. The executed notebook therefore uses its clearly labelled synthetic demonstration. These values must not be represented as MzansiConnect project performance.

## Baseline comparison

Stratified 5-fold cross-validation on the 60% training portion:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| Raw baseline logistic | 0.581 ± 0.017 | 0.529 ± 0.048 | 0.197 ± 0.060 | 0.279 ± 0.048 | 0.568 ± 0.032 | 0.489 ± 0.025 |
| Engineered logistic + L1 | 0.624 ± 0.020 | 0.571 ± 0.036 | 0.452 ± 0.036 | 0.503 ± 0.025 | 0.656 ± 0.025 | 0.566 ± 0.030 |

The machine-readable table is [phase10_baseline_comparison.csv](../data/results/phase10_baseline_comparison.csv).

## Synthetic change

In the synthetic demonstration, PR-AUC improved by approximately **+0.077** under cross-validation (from 0.489 to 0.566). This change should not be used to name a winning project feature until an ablation is run with the real tables and identical folds.

The notebook's validation diagnostic and pipeline saving are demonstrations. The fitted pipeline is stored at [phase10_feature_pipeline.joblib](../models/phase10_feature_pipeline.joblib).

## Feature winner

No project feature is declared the winner here: the synthetic target was constructed from several signals and the notebook has not run a controlled feature-family ablation. With project data, add feature families one at a time to the raw baseline and compare PR-AUC/ROC-AUC with the same cross-validation splits. The engineered feature(s) with the statistically and practically largest controlled change should be reported, together with a plausible explanation.

## Checkpoint answers

- **Why fit the scaler on training only?** A scaler fitted on validation or test observations incorporates held-out distribution information. This leaks that data and makes scaling, and therefore evaluation, optimistic or invalid. All preprocessors should be fitted in training folds or on training data only.
- **Why might preprocessing leak?** Encoders, imputers, scalers, quantile capping limits, power/log transformations, and feature selectors can all estimate parameters from rows they should not see.
