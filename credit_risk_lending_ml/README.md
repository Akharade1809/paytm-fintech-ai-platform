# Part 2 — Credit Risk & Lending ML

## Seed Data

- Applicants: 400
- Default rate: 20.25%
- Missing `credit_bureau_score`: 80 rows (20.00%)
- Transaction-behaviour rows: 265
- Seeded anomalies: 15
- Random seed: 42

## Model Comparison

| Model | ROC-AUC | PR-AUC | F1 | Recall | Precision |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.718750 | 0.372296 | 0.368421 | 0.350000 | 0.388889 |
| Random Forest | 0.660000 | 0.286065 | 0.380952 | 0.400000 | 0.363636 |

### Selected Model

Random Forest is selected for the downstream risk-pricing analysis because
it achieved the higher recall (0.40) and F1 score (0.380952) on the held-out
test set. This prioritizes identifying more actual defaults while retaining
the stronger F1 performance among the two tested models.

## Risk Pricing

The Random Forest model was used to generate predicted default
probabilities for the held-out test set.

| Risk Band | Default Probability | Interest Rate |
|---|---:|---:|
| Low | 0% - 10% | 10% |
| Medium | 10% - 20% | 14% |
| High | 20% - 40% | 18% |
| Very High | 40%+ | 24% |

The 100 held-out applicants were distributed across the bands as follows:

| Risk Band | Applicants |
|---|---:|
| Low | 20 |
| Medium | 17 |
| High | 35 |
| Very High | 28 |

## Isolation Forest Anomaly Detection

An Isolation Forest was trained on transaction-behaviour features
`txn_hour`, `is_new_device`, and `txn_amount_inr` using
`contamination=0.05` and `random_state=42`.

The model detected 14 anomalies out of 265 transaction-behaviour rows.
The seeded dataset contains 15 known anomalies.

| Metric | Result |
|---|---:|
| Detected anomalies | 14 |
| Seeded anomalies | 15 |
| Anomaly recall | 66.67% |

The anomaly recall reflects the result of the required contamination
setting without tuning the model specifically to the seeded anomaly labels.

## Random Forest Feature Importance

The Random Forest feature importance results show that the largest
contributions came from monthly income, credit utilization ratio,
UPI monthly inflow, bounced payments, and credit bureau score.

The three most important features were monthly income (25.16%),
credit utilization ratio (17.82%), and UPI monthly inflow (13.99%).
Bounced payments and credit bureau score contributed 11.88% and
10.55%, respectively.

The `is_thin_file` feature had a lower importance of 1.48%. This does
not mean thin-file status is irrelevant; it indicates that, within this
seeded dataset and this Random Forest model, it contributed less to the
model's predictive splits than the higher-ranked features.

## Bias Awareness

The credit-risk model may create unequal outcomes across applicant groups,
particularly for thin-file applicants and applicants with different
employment types. In this dataset, 80 of the 400 applicants (20%) have a
missing credit bureau score and are classified as thin-file applicants.
Although the missing bureau scores are handled using a median calculated
only from the training set, this imputation replaces individual missing
information with a population-level value and may reduce meaningful
differences between applicants. The `is_thin_file` indicator is retained
so that the model can still distinguish applicants who originally lacked
a bureau score.

Employment type is also included as a categorical model feature. The
Random Forest feature-importance results show relatively small importance
for the employment-type categories compared with income, credit
utilization, UPI inflow, bounced payments, and credit bureau score.
However, low feature importance alone does not establish that the model
has no disparate impact.

The model comparison also shows that performance can vary depending on
the metric being prioritized. Logistic Regression achieved higher
ROC-AUC and PR-AUC, while Random Forest achieved higher recall and F1 on
the held-out test set. Therefore, model selection should not rely only
on overall accuracy or a single metric. Recall and other performance
measures should be monitored across relevant applicant groups where
sufficient data exists.

In a production lending system, fairness monitoring should include
comparing approval rates, predicted-risk distributions, false-positive
rates, false-negative rates, and recall across relevant groups. The
model should also be periodically re-evaluated for changes in applicant
mix and data quality. If material disparities are identified, the
features, preprocessing approach, thresholds, and model should be
reviewed before deployment.

## Final Model Recommendation

Random Forest is selected as the final model for the required downstream
risk-pricing analysis. On the held-out test set, it achieved an F1 score
of 0.380952 and recall of 0.400000, compared with 0.368421 F1 and 0.350000
recall for Logistic Regression.

Logistic Regression performed better on ROC-AUC (0.718750 versus 0.660000)
and PR-AUC (0.372296 versus 0.286065). However, Random Forest provided the
higher recall and F1, which are prioritized here because identifying
actual defaults is important in the lending-risk use case.

This recommendation applies to the seeded assignment dataset and should
not be treated as evidence that Random Forest would necessarily be the
best model in production.