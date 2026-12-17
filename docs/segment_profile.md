# Phase 13 — Customer Segment Profile

**Data status:** the project CSVs are absent, so this page profiles the notebook's clearly labelled synthetic fallback. It is illustrative, not MzansiConnect evidence.

The full profile is in [phase13_segment_profile.csv](../data/results/phase13_segment_profile.csv). The customer-level labels are in [customer_segments.csv](../data/processed/customer_segments.csv).

| Synthetic segment | Typical profile | Post-cluster churn audit | Suggested retention action | Why |
|---|---|---:|---|---|
| Rural value seekers | Rural profile, lower usage/revenue, low support burden | See CSV | Rural/low-cost connectivity offer and network-quality check | Address likely access/value constraints without assuming a high-value upsell. |
| Mainstream mixed customers | Mid-range tenure and usage/revenue; mixed voice and rural profile | See CSV | Standard lifecycle check-in and relevant plan-value review | Broad segment; test a low-cost generic intervention before personalization. |
| High-value customers | High revenue and voice/usage, generally lower support burden | See CSV | Priority proactive relationship manager and loyalty/plan-value check | Protect high remaining value, but avoid blanket discounts. |
| Support-heavy customers | High ticket count and support burden | See CSV | Contact-center root-cause review and service recovery | Fix unresolved pain points rather than only offer a discount. |
| Quiet disengagers | Lower recent usage slope/data profile | See CSV | Re-engagement message, usage-health check, and tailored bundle | Detect silent decline early; use low-friction outreach first. |

Names and actions are illustrative and should be remapped from real K-Means centres/profiles. Churn was not used to form clusters; it is only reported for post-clustering validation.

## Model and validation

The notebook standardizes seven numeric segmentation features, compares k=2–7 using elbow and silhouette plots, selects k=5 for the synthetic demonstration, and compares K-Means with Ward hierarchical clustering. PCA two-dimensional explained variance and plots are produced in the notebook.

Cluster stability is measured with adjusted Rand index across seeds. The exact synthetic seed stability should be read from executed notebook output rather than asserted from a non-executed narrative.

## Checkpoint answers

- **How decide between k=3 and k=6 if silhouettes are similar?** Prefer fewer clusters if there is no stronger business or elbow justification, especially if the extra clusters are small or redundant. Choose six only if segments are distinct, stable, sufficiently sized, manager-readable, and actionable.
- **Why is clustering harder to evaluate?** There is no observed ground truth. Label IDs are arbitrary, results depend on features/scaling/distance/objective, internal metrics may reward compactness/separation rather than usefulness, and external validation requires business outcomes and stability.
