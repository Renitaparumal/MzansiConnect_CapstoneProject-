# MzansiConnect Churn Model Card

**Status:** synthetic demonstration in this repository checkout. Replace these contents and rerun with project data before operational use.

## Intended use

Rank active MzansiConnect customers for retention outreach. The model is intended for campaign prioritization, not an automatic cancellation decision or punitive action.

## Data

- Unit: customer.
- Target: `churned`.
- Prediction point: reference date, with only information available before the churn outcome.
- Synthetic notebooks create numeric behaviour/profile fields and province/gender for demonstration.
- Excluded: identifiers, cancellation reason, post-outcome fields, and future/revenue-derived fields.

## Training and evaluation

The 60/20/20 split is stratified; random seed is 42. Training is used for cross-validation and model selection, validation for threshold selection, and test for one locked final evaluation. Pipelines fit preprocessing inside training/CV folds.

Five synthetic candidates are compared: logistic, k-NN, decision tree, random forest, and gradient boosting. Class weights are used for supported tree models and threshold tuning is used to address operating-point imbalance.

The synthetic locked-test metrics are in [phase12_locked_test.csv](../data/results/phase12_locked_test.csv). They are not MzansiConnect performance.

## Synthetic result

| Metric | Test |
|---|---:|
| Accuracy | 0.806 |
| Precision | 0.530 |
| Recall | 0.949 |
| F1 | 0.680 |
| ROC-AUC | 0.954 |
| PR-AUC | 0.904 |
| Brier score | 0.071 |

The validation-selected threshold was 0.25. The high synthetic recall came partly from lowering the threshold and should not be interpreted as production capability.

## Cost assumption

Illustrative validation profit analysis assumes R50 per call and R1,200 for each successfully saved customer. A true profit formula needs save probability, remaining revenue, campaign success, and false-positive/negative consequences; these synthetic assumptions are not company estimates.

## Interpretation

The notebook reports permutation importance and calibration. Synthetic business insights should not be claimed until project data and controlled analyses are available. For real deployment, report group error rates and inspect whether province, age, or gender differences are statistically and practically meaningful.

Three synthetic hypotheses for later project-data validation are:

1. Customers with shorter tenure or unfavourable usage trends may need earlier lifecycle outreach.
2. High support burden or low satisfaction may indicate a recoverable service problem rather than only a churn score.
3. Contract/payment-risk segments may respond differently to incentives and should be tested rather than automatically targeted.

## Limitations and risks

- Raw project customer, usage, and ticket files are absent.
- Synthetic data may not represent South African customer behaviour or real class balance.
- Correlated features can destabilize importance.
- Threshold 0.25 may create high outreach volume and false positives.
- Calibration may differ by cohort/time and requires monitoring.
- Fairness checks can be limited by missing or unreliable protected attributes.
- Distribution drift, POPIA obligations, consent, access controls, and model monitoring require governance.

## Go/no-go

Do not deploy from synthetic results. Deploy only after project data leakage review, external or temporal validation where appropriate, stakeholder approval, calibration, fairness review, security review, and capacity/cost validation.
