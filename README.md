# Paytm Fintech AI Platform

Multi-part fintech analytics and AI platform covering payments and fraud analytics, credit-risk lending ML, and AI-assisted investment advisory. Organized as three independent assignment parts, each with its own project directory, data, scripts, outputs, and detailed README.

1. **Part 1 — Payments & Fraud Analytics** — `payments_fraud_analytics/`
2. **Part 2 — Credit Risk & Lending ML** — `credit_risk_lending_ml/`
3. **Part 3 — AI Advisory & Blockchain** — `ai_advisory_blockchain/`

This root README covers repository-wide setup, dependencies, and execution. Assignment-specific requirements, data definitions, model/financial details, results, and submission checklists live in each part's own README.

---

## 1. Repository Structure

```text
paytm-fintech-ai-platform/
├── README.md
├── requirements.txt
├── payments_fraud_analytics/
│   ├── README.md
│   ├── generate_data.py        # seed-data generator (seed 42) — run first
│   ├── create_database.py      # builds the SQLite schema from the CSVs
│   ├── reconcile.py            # reconcile_payments(ledger_df, gateway_df)
│   ├── dashboard.py            # generates the 4 dashboard chart images
│   ├── sql_queries.sql         # 7 SQL queries with required clause coverage
│   ├── data/
│   │   ├── merchants.csv       # 40 merchants
│   │   ├── users.csv           # 350 established + 15 burner-account users
│   │   ├── ledger.csv          # 547-row transaction ledger
│   │   └── gateway_export.csv  # deliberately-discrepant gateway copy
│   ├── database/
│   │   └── paytm_payments.db   # normalized SQLite database
│   ├── workbook/
│   │   └── merchant_workbook.xlsx  # VLOOKUP/HLOOKUP/nested-IF/pivot workbook
│   └── dashboard/
│       ├── headline.png
│       ├── trends.png
│       ├── breakdown.png
│       └── details.png
│
├── credit_risk_lending_ml/
│   ├── README.md
│   ├── generate_data.py
│   ├── modeling.py
│   ├── data/
│   └── results/
│
└── ai_advisory_blockchain/
    ├── README.md
    ├── investor_profiles.py
    ├── stock_universe.py
    ├── disclosure_snippets.py
    ├── mock_llm.py
    ├── advisory_engine.py
    ├── disclosure_extractor.py
    ├── disclosure_ledger.py
    ├── debate_engine.py
    ├── dcf.py
    ├── data/
    └── results/
```

## 2. Project Parts

| Part | Directory | Covers | Details |
|---|---|---|---|
| 1 — Payments & Fraud Analytics | `payments_fraud_analytics/` | Deterministic payment data, merchant workbook, SQLite fraud queries, gateway reconciliation, 4-layer dashboard | [README](payments_fraud_analytics/README.md) |
| 2 — Credit Risk & Lending ML | `credit_risk_lending_ml/` | Applicant/transaction data, thin-file detection, Logistic Regression + Random Forest, risk pricing, Isolation Forest anomaly detection, bias review | [README](credit_risk_lending_ml/README.md) |
| 3 — AI Advisory & Blockchain | `ai_advisory_blockchain/` | Investor profiling, CAPM analysis, MOCK_LLM advisory, disclosure extraction + SHA-256 verification, investment debate, DCF valuation & sensitivity | [README](ai_advisory_blockchain/README.md) |

## 3. Prerequisites

- Python 3.10+
- Git
- SQLite3 (for Part 1)
- pip, venv

```bash
python3 --version
git --version
sqlite3 --version
python3 -m pip --version
```

## 4. Environment Setup

One shared virtual environment at the repo root.

```bash
python3 -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows
.venv\Scripts\activate
```

## 5. Install Dependencies

All dependencies, pinned to exact versions to avoid environment drift, are in `requirements.txt`:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip list
```

| Library | Version | Purpose |
|---|---|---|
| pandas | 3.0.5 | Data manipulation and analysis |
| numpy | 2.5.2 | Numerical computation |
| matplotlib | 3.11.1 | Dashboard and analytical visualizations |
| openpyxl | 3.1.5 | Excel workbook handling |
| scikit-learn | 1.9.0 | Machine learning and anomaly detection |

Part 3's advisory workflow runs in deterministic `MOCK_LLM` mode and uses only the standard library (`hashlib`) for disclosure hashing — no external LLM API key required.

## 6. Clean Setup From Scratch

```bash
git clone <repository-url>
cd paytm-fintech-ai-platform

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

python --version
pip --version
```

## 7. Running the Projects

Run each part from its own project directory — scripts use relative paths (`data/`, `database/`, `dashboard/`, `results/`).

### 7.1 Part 1 — Payments & Fraud Analytics

```bash
cd payments_fraud_analytics
python3 generate_data.py                                   # writes data/
python3 create_database.py                                 # writes database/paytm_payments.db
sqlite3 database/paytm_payments.db < sql_queries.sql        # or any SQLite client
python3 reconcile.py                                        # prints the 4 discrepancy counts
python3 dashboard.py                                        # writes dashboard/
cd ..
```

`workbook/merchant_workbook.xlsx` is a committed artifact (built in Google Sheets, exported to `.xlsx`) — open it directly, no script builds it.

### 7.2 Part 2 — Credit Risk & Lending ML

```bash
cd credit_risk_lending_ml
python generate_data.py
python modeling.py     # validation, thin-file ID, split, imputation, LR + RF, pricing, Isolation Forest, feature importance
cd ..
```

### 7.3 Part 3 — AI Advisory & Blockchain

```bash
cd ai_advisory_blockchain
python advisory_engine.py
python disclosure_extractor.py
python debate_engine.py
python dcf.py
cd ..
```

Full workflow details and results are in each part's README (linked in §2).

## 8. Reproducibility

All three parts use deterministic, seeded inputs:

- **Part 1**: random seed 42.
- **Part 2**: deterministic generated applicant and transaction datasets.
- **Part 3**: deterministic investor profiles, stock metrics, disclosure snippets, advisory/debate logic, and DCF assumptions.

Recorded outputs committed in each project directory are the evidence of the executed runs.

## 9. Generated Artifacts

Kept inside their own project directories, not at repo level, so the three parts stay independent:

- **Part 1**: `payments_fraud_analytics/{data,database,workbook,dashboard}/`
- **Part 2**: `credit_risk_lending_ml/{data,results}/`
- **Part 3**: `ai_advisory_blockchain/{data,results}/`

## 10. SQLite (Part 1)

```bash
sqlite3 --version
cd payments_fraud_analytics
python3 create_database.py                                 # writes database/paytm_payments.db
sqlite3 database/paytm_payments.db < sql_queries.sql
```

## 11. Excel Workbook (Part 1)

`payments_fraud_analytics/workbook/merchant_workbook.xlsx` is a committed submission artifact — not generated by a script. Open it in Excel, LibreOffice Calc, or Google Sheets. Structure and formulas are documented in `payments_fraud_analytics/README.md`.

## 12. Execution Convention

Always run each project's scripts from its own project directory (relative paths):

```bash
cd payments_fraud_analytics && python generate_data.py
cd credit_risk_lending_ml && python generate_data.py
cd ai_advisory_blockchain && python advisory_engine.py
```

## 17. Verify Installation

```bash
python -c "import pandas, numpy, matplotlib, openpyxl, sklearn; print('Dependencies OK')"
ls   # expect: payments_fraud_analytics  credit_risk_lending_ml  ai_advisory_blockchain
```

## 18. Full Verification Run

```bash
# Part 1
cd payments_fraud_analytics
python3 generate_data.py
python3 create_database.py
sqlite3 database/paytm_payments.db < sql_queries.sql
python3 reconcile.py
python3 dashboard.py
cd ..

# Part 2
cd credit_risk_lending_ml
python generate_data.py
python modeling.py
cd ..

# Part 3
cd ai_advisory_blockchain
python advisory_engine.py
python disclosure_extractor.py
python debate_engine.py
python dcf.py
cd ..
```

## 19. Documentation Map

| Part | Project | Detailed README |
|---|---|---|
| 1 | Payments & Fraud Analytics | [payments_fraud_analytics/README.md](payments_fraud_analytics/README.md) |
| 2 | Credit Risk & Lending ML | [credit_risk_lending_ml/README.md](credit_risk_lending_ml/README.md) |
| 3 | AI Advisory & Blockchain | [ai_advisory_blockchain/README.md](ai_advisory_blockchain/README.md) |

Use the relevant project README for: assignment-specific requirements, data definitions, model details, SQL details, financial calculations, results, interpretations, and submission checklists.
