# MzansiConnect Phase 9 — Problem Statement

## Business problem

MzansiConnect wants to identify customers likely to churn so that a retention team can intervene before cancellation. The campaign is capacity constrained: the team can make only 500 customer calls per month.

## Prediction specification

- **Unit:** one active customer.
- **Target:** `churned` (1 = the customer churned; 0 = retained).
- **Prediction time point:** as of a chosen reference date, using information available up to that date and before any cancellation outcome or cancellation reason.
- **Baseline inputs:** only a small set of raw, prediction-time customer features. The notebook automatically prefers `tenure_months`, `age`, `monthly_data_gb`, and `monthly_charge` when they exist and otherwise uses up to three numeric customer fields. It excludes identifiers and the target.
- **Prediction horizon:** the churn period defined by the source dataset (document and version the horizon once the project CSV is available).

The retained-data rule is important: cancellation reason, post-cancellation interactions, future usage, future revenue, and any target-derived field must not enter the feature matrix.

## Costs and business trade-offs

A **false positive** means calling a customer who would have remained. The main costs are R50 call cost, agent time, possible annoyance, and the loss of a call slot.

A **false negative** means failing to call a customer who will churn. The cost is the lost remaining customer revenue; the prompt provides an illustrative saved-customer value of R1,200. The exact campaign value and success probability should be validated with Finance and the retention team.

With 500 calls per month, ranking customers is more useful than a pure overall-classification decision: the relevant operating view is precision among the 500 highest-risk customers (precision at K) and/or recall captured in those calls. The final later-model threshold should be selected using campaign economics, not automatically at 0.5.

## Success metrics

- **Primary:** PR-AUC (average precision), because it directly represents ranking performance for the minority churn class.
- **Capacity metric:** precision at K (or recall at K), for the capacity available to the retention team.
- **Secondary:** recall, F1, ROC-AUC, and the confusion matrix at 0.5.
- **Reality check:** accuracy. Accuracy is reported but is not a success criterion.

PR-AUC is preferred for model selection under imbalance; ROC-AUC can look optimistic when the large retained class dominates. Recall matters if missed churners are expensive, while precision matters if calls are scarce and false contacts are costly. F1 summarizes the balance but may not encode the actual R50/R1,200 asymmetry. Later phases should tune a threshold using an explicit cost or profit calculation.

## Evaluation plan

Set `random_state=42`. Split 20% for test, and split the remaining 80% into 75% training and 25% validation (`60/20/20` overall), using stratified splits on the target. Preprocessing is fitted only within training folds or on training data; the test set is locked until the final, single test evaluation.

The baseline notebook uses stratified cross-validation on the training portion, a majority-class dummy classifier, and a logistic regression pipeline for a small raw-feature set. It reports mean and standard deviation for accuracy, precision, recall, F1, ROC-AUC, and PR-AUC (average precision). The 0.5 confusion matrix is calculated for validation so that test data remain untouched.

## Data availability and reproducibility

This repository checkout does not contain `data/raw/customers.csv`. The notebook therefore uses a clearly labelled, reproducible synthetic demonstration if that file is absent. Synthetic output must not be presented as MzansiConnect project performance. Once the project CSV is supplied at `data/raw/customers.csv`, rerun the notebook and replace synthetic metrics with project metrics.

## Checkpoint answers

### Why is accuracy poor for this dataset?

If only roughly 21% of customers churn, a classifier that predicts no customer will churn can be around 79% accurate while finding no churners. Accuracy combines retained and churned outcomes and gives no insight into the minority class that the campaign needs to find.

### What is preprocessing leakage?

Data leakage is using information unavailable at prediction time or estimating a preprocessing parameter with information that should be held out. Fitting an imputer, scaler, encoder, feature selector, or outlier rule on the full dataset (including validation/test rows) leaks their distributions and labels into training. Use pipelines and fit them only on training folds or training data; in nested/split workflows, preprocess inside each training fold.
