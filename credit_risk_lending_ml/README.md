# Part 2 — Credit Risk & Lending ML

Credit-risk and lending analytics pipeline: deterministic data generation, thin-file detection, leakage-safe preprocessing, default-risk modelling, risk-based pricing, transaction anomaly detection, and bias review.

## Project Structure

```text
credit_risk_lending_ml/
├── README.md
├── generate_data.py
├── modeling.py
├── data/
│   ├── credit_applicants.csv
│   └── txn_behaviour.csv
└── results/
    └── ...
```

## Reproduce

```bash
cd credit_risk_lending_ml
python generate_data.py   # writes data/credit_applicants.csv, data/txn_behaviour.csv
python modeling.py        # split, impute, train, price, detect anomalies
```

## Data

| Dataset | Rows | Notes |
|---|---:|---|
| Credit applicants | 400 | fields: `applicant_id`, `age`, `monthly_income_inr`, `existing_loans_count`, `credit_utilization_ratio`, `upi_monthly_inflow_inr`, `bounced_payments_count`, `credit_bureau_score`, `employment_type`, `default` |
| Transaction behaviour | 265 | fields: `txn_id`, `applicant_id`, `txn_hour`, `is_new_device`, `txn_amount_inr`, `channel`; 15 seeded anomalies |

- Target: `default` (1 = default, 0 = non-default)
- Default rate: 20.25%
- Missing `credit_bureau_score`: 80 rows (20.00%) → these are **thin-file** applicants (`is_thin_file` retained as a feature, not dropped)
- Random seed: 42

## Train/Test Split & Preprocessing

| Dataset | Rows | Default Rate |
|---|---:|---:|
| Training | 300 | 20.33% |
| Test | 100 | 20.00% |

Bureau-score median is computed **from the training set only** (612.0) and used to impute missing scores in both splits — avoids test-set leakage. Processed feature matrices: training `(300, 11)`, test `(100, 11)`. Employment type is one-hot encoded.

## Model Comparison

| Model | ROC-AUC | PR-AUC | F1 | Recall | Precision |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.7188 | 0.3723 | 0.3684 | 0.35 | 0.3889 |
| Random Forest | 0.6600 | 0.2861 | 0.3810 | 0.40 | 0.3636 |

**Selected: Random Forest**, for downstream risk pricing — higher recall (0.40) and F1 (0.3810) on the held-out test set, prioritizing catching actual defaults. Logistic Regression is stronger on ROC-AUC/PR-AUC (better overall ranking), so the choice is metric-dependent, not universal.

## Risk Pricing

| Risk Band | Default Probability | Interest Rate | Test-Set Applicants |
|---|---:|---:|---:|
| Low | 0–10% | 10% | 20 |
| Medium | 10–20% | 14% | 17 |
| High | 20–40% | 18% | 35 |
| Very High | 40%+ | 24% | 28 |

Very-high-risk applicants should also get manual review before approval.

## Transaction Anomaly Detection

Isolation Forest on `txn_hour`, `is_new_device`, `txn_amount_inr` (`contamination=0.05`, `random_state=42`).

| Metric | Result |
|---|---:|
| Detected anomalies | 14 |
| Seeded anomalies | 15 |
| Anomaly recall | 66.67% |

## Random Forest Feature Importance

| Feature | Importance |
|---|---:|
| Monthly income | 25.16% |
| Credit utilization ratio | 17.82% |
| UPI monthly inflow | 13.99% |
| Bounced payments count | 11.88% |
| Credit bureau score | 10.55% |
| Age | 8.83% |
| Existing loans count | 5.43% |
| Employment type (self-employed) | 2.03% |
| Employment type (salaried) | 1.96% |
| Thin-file indicator | 1.48% |
| Employment type (gig) | 0.86% |

## Bias Awareness

- Thin-file applicants: 80/400 (20%) — handled via training-only median imputation + `is_thin_file` flag, not exclusion.
- Employment type carries low feature importance here, but that alone doesn't rule out disparate impact.
- Model choice trades off metrics (LR: ROC-AUC/PR-AUC; RF: recall/F1) — no single metric should drive selection.
- Production use should monitor approval rates, risk distributions, and false-positive/negative rates across applicant groups, and treat model probability as input to policy review, not a final decision.

## Key Results

| Metric | Result |
|---|---:|
| Applicants | 400 |
| Transaction records | 265 |
| Default rate | 20.25% |
| Thin-file applicants | 80 (20.00%) |
| Training-only bureau median | 612.0 |
| Logistic Regression ROC-AUC / PR-AUC | 0.7188 / 0.3723 |
| Random Forest ROC-AUC / PR-AUC | 0.6600 / 0.2861 |
| Isolation Forest anomaly recall | 66.67% (14/15) |

## Submission Artifacts

```text
credit_risk_lending_ml/
├── README.md
├── generate_data.py
├── modeling.py
├── data/
│   ├── credit_applicants.csv
│   └── txn_behaviour.csv
└── results/
```
