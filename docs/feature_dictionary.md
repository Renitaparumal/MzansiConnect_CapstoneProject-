# Phase 10 — Feature Dictionary

## Rules

Features are built only from customer/profile, usage, and support observations available at or before the 30 June 2026 prediction reference date. Cancellation reason and post-prediction outcomes are excluded. Aggregates are joined by `customer_id`.

## Feature catalog

| Feature | Family | Definition | Manager meaning |
|---|---|---|---|
| `tenure_months` | Tenure/lifecycle | Months from signup to reference date, or source tenure | How long the customer has been with MzansiConnect. |
| `signup_year` | Tenure/lifecycle | Customer signup year | Captures lifecycle/cohort effects. |
| `new_customer` | Tenure/lifecycle | 1 if tenure is under 6 months | Flags customers still in onboarding. |
| `avg_data`, `max_data`, `min_data` | Usage level | Mean, maximum, and minimum monthly data usage | Typical and range of data consumption. |
| `avg_voice`, `max_voice`, `min_voice` | Usage level | Mean, maximum, and minimum monthly voice usage | Typical voice activity and extremes. |
| `avg_sms`, `max_sms`, `min_sms` | Usage level | Mean, maximum, and minimum monthly SMS use | Typical SMS activity and extremes. |
| `data_to_voice_ratio` | Usage level | Average data divided by average voice | Compares digital to voice behaviour. |
| `data_change_first_last` | Usage trend | Last observed data usage minus first | Overall usage change across the window. |
| `data_pct_drop_last3` | Usage trend | Change from first to last in the last three observations, divided by starting value | Direction of recent disengagement. |
| `data_slope` | Usage trend | Slope of a linear fit to monthly data | Whether usage has been trending down/up. |
| `data_cv`, `voice_cv`, `sms_cv` | Usage trend | Population coefficient of variation by usage type | Behaviour volatility/irregularity. |
| `recent_usage_decline` | Usage trend | 1 if data slope is negative | Simple negative-usage trend flag. |
| `avg_revenue`, `max_revenue`, `min_revenue` | Revenue | Mean, maximum, and minimum monthly revenue | Revenue level. |
| `revenue_per_gb` | Revenue | Mean revenue divided by mean data usage | Monetization per usage unit. |
| `revenue_volatility` | Revenue | Monthly revenue population standard deviation | Revenue instability. |
| `low_revenue_months` | Revenue | Number of months below the 25th percentile for that customer | Persistent low-revenue periods. |
| `ticket_count` | Support | Number of available prediction-time tickets | Support burden. |
| `unresolved_ticket_share` | Support | Share of open/pending/unresolved/escalated tickets | Proportion of unresolved demand. |
| `avg_resolution_time`, `max_resolution_time` | Support | Mean and maximum resolution time | Typical and worst support resolution. |
| `avg_satisfaction` | Support | Mean ticket satisfaction score | Typical customer support experience. |
| `billing_ticket_share` | Support | Share of billing-category tickets | Whether complaints are billing concentrated. |
| `no_contract` | Customer profile | 1 if the customer is not on a contract product | Flag for contract flexibility. |
| `rural_flag` | Customer profile | 1 for a rural customer | Captures rural service context. |
| `no_contract_rural` | Interaction | No-contract flag × rural flag | Contract risk in a rural context. |
| `no_contract_recent_decline` | Interaction | No-contract flag × recent usage decline | Disengaging flexible-contract customer. |
| `many_tickets_low_satisfaction` | Interaction | Above-median ticket count and below-median satisfaction | High-burden, poor-experience interaction. |
| `short_tenure_decline` — own feature | Own interaction | Short tenure (<12 months) × recent usage decline | Onboarding customer losing engagement. |
| `tickets_per_tenure_month` — own feature | Own support burden | Ticket count divided by tenure in months (minimum 1) | Support burden adjusted for customer lifetime. |
| `recent_low_revenue` — own feature | Own revenue trend | 1 if most recent revenue is below customer mean | Whether the customer has recently weakened financially. |

Additional profile fields (`income_band`, `province`, `plan`, `device_tier`, `payment_method`) can be retained as pipeline inputs where present.

## Encoding choices

- **Nominal one-hot:** province, plan, device tier, payment method, and other non-ordered categories have no numeric distance; one-hot encoding avoids implying an order.
- **Ordinal:** `income_band` is ordered (for example Low < Middle < High) and should use an explicitly ordered `OrdinalEncoder`. Unknown values are handled safely.
- **Numeric:** usage, revenue, tenure, and support aggregates are imputed and scaled for logistic regression. Heavily skewed variables can use log1p before scaling.

## Missingness and outliers

Imputation is inside folds/pipelines. Numeric median imputation and missing indicators are used where meaningful. Categorical most-frequent imputation is used with one-hot encoding. Raw missingness can be informative for support fields, so missing indicators are included for numeric support and usage columns.

Outliers are deliberately capped at training-fitted 1st/99th percentiles for usage/revenue-style fields, rather than deleted: extreme values can represent heavy users or commercial customers, and deletion can discard useful signal. Capping limits disproportionate influence. Other fields may remain uncapped if capping is not justified.
