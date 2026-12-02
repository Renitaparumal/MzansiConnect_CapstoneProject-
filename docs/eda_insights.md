# Phase 8: EDA Insights

**Data:** 6,000 synthetic customer records; monthly usage from January-June 2026; churn status through 31 July 2026. All patterns below are descriptive associations, not causal findings. Segment rates should be reviewed with their denominators in the notebook and customer-level table.

## Ten insights

1. **One customer in five churned.** → 1,261 of 6,000 customers churned (21.0%). → Retention work is material, but success should be measured against a defined baseline and holdout rather than raw contacts or saves.

2. **No-contract customers have higher observed churn than 24-month customers.** → Churn is 25.7% (1,003/3,899) for no-contract customers and 10.8% (91/841) for 24-month contracts. → Test retention options by customer segment, but adjust for plan and customer mix; this comparison does not show that contracts cause retention.

3. **Mean data use among eventual churners starts a sustained decline in March.** → Churned customers' monthly mean is 4.03 GB in February, 3.66 GB in March, and 2.61 GB by June; retained customers remain around 4.5 GB over the same period. January-to-June mean usage for churners falls about 36%. → A rolling usage trend may support earlier outreach, but establish a prediction cutoff and validate prospectively before operational use.

4. **A sequence of three consecutive monthly usage drops marks a high-risk cohort.** → The Phase 5 query identifies 796 customers with four valid consecutive readings and three successive declines; 49.1% churned versus 16.7% without that pattern. → Evaluate a leakage-safe trend feature against a temporal holdout; do not treat the association as proof that falling usage causes cancellation.

5. **Rated support experience is lower for customers who churned.** → Average ticket satisfaction is 2.30/5 for churned customers and 2.98/5 for retained customers; only 2,429 of 3,493 tickets have a score. → Review low-score follow-up and improve rating coverage; account for the fact that unrated tickets and customers may differ from rated ones.

6. **Customers with any support ticket show higher churn than customers with none.** → 666/2,462 ticketing customers churned (27.1%), versus 595/3,538 without tickets (16.8%). → Use repeat contact as a service-recovery signal, not as evidence that contacting support itself causes churn.

7. **Three or more tickets identifies a small, elevated-risk segment.** → 84 of 203 customers with at least three tickets churned (41.4%), compared with 21.0% overall. → Consider prioritized human review for repeated contacts, while checking the small segment's stability and the cost/benefit of intervention.

8. **Rural churn is higher than urban churn in these records.** → Rural churn is 25.6%, urban 20.5%, and peri-urban 17.8%. → Investigate network quality and service access by location; validate with current, representative data and monitor fairness before targeting.

9. **Churn differs across provinces, but rankings are not uniformly stable.** → Eastern Cape is at 24.0% and North West at 23.3%, against 21.0% overall; Northern Cape has only 193 customers. → Prioritize investigation using rates plus sample sizes, and avoid ranking small groups as if their estimates were equally precise.

10. **Monthly revenue declined modestly during the six-month window.** → Total usage revenue fell 2.4% from January to June 2026. → Monitor revenue alongside churn and customer counts; the trend alone does not identify a cause or justify a retention offer.

## Modelling hypotheses to test

- Customers with three consecutive month-on-month data-usage declines have higher subsequent churn odds than otherwise similar customers. Define the feature window before the prediction date and compare with a simpler threshold such as a greater-than-30% three-month drop.
- A more negative data-usage slope or lower latest-to-first usage ratio adds out-of-time predictive value beyond average usage level.
- Lower pre-cutoff satisfaction, more repeat tickets, or unresolved contacts provide incremental signal after controlling for plan, tenure, and usage trends.
- Plan and settlement type retain useful predictive signal after adjustment for other customer characteristics; assess subgroup calibration and error rates before using these features.

## Leakage and validation safeguards

`cancellation_reason` is deliberately excluded from `data/processed/customer_level_table.csv`: it is recorded after cancellation and directly reveals outcome information. `customer_id` is retained only as a join key and must not enter the predictor matrix; `churned` is the target, not a feature. Usage and ticket aggregates in this EDA summarize January-June records, so a deployed model must rebuild them using only events available before its prediction cutoff. Use customer-level splits and an out-of-time test period; fit imputers and any feature-selection steps on training data only.