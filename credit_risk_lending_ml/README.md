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