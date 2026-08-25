# Part 1 — Payments & Fraud Analytics

Paytm vertical: Payments (UPI/wallet/QR merchant payments). This part builds a merchant workbook
(spreadsheet), a normalized SQL fraud-detection schema, a Python reconciliation engine, and a
four-layer analytics dashboard, all against one synthetic, seeded (seed 42) transactions dataset.

## Contents

```
payments_fraud_analytics/
├── generate_data.py        # seed-data generator (seed 42) — run first
├── data/
│   ├── merchants.csv       # 40 merchants
│   ├── users.csv           # 350 established + 15 burner-account users
│   ├── ledger.csv          # 547-row transaction ledger
│   └── gateway_export.csv  # deliberately-discrepant gateway copy of the ledger
├── workbook/
│   └── merchant_workbook.xlsx   # Part A — VLOOKUP/HLOOKUP/nested-IF/pivot workbook
├── create_database.py      # builds the SQLite schema from the CSVs
├── database/
│   └── paytm_payments.db   # Part B — normalized SQLite database
├── sql_queries.sql         # Part B — 7 SQL queries with required clause coverage
├── reconcile.py            # Part C — reconcile_payments(ledger_df, gateway_df)
├── dashboard.py            # Part D — generates the 4 dashboard chart images
└── dashboard/
    ├── headline.png
    ├── trends.png
    ├── breakdown.png
    └── details.png
```

Setup/install steps (venv, `requirements.txt`) are documented in the root [README.md](../README.md).

## How to run, end to end

Run every script with `payments_fraud_analytics/` as the working directory — all scripts use
relative paths (`data/...`, `database/...`, `dashboard/...`).

```bash
cd payments_fraud_analytics

# 1. Generate the seeded dataset (writes into data/)
python3 generate_data.py

# 2. Build the SQLite database from the CSVs (writes database/paytm_payments.db)
python3 create_database.py

# 3. Run the SQL queries against the database (any SQLite client, or sqlite3 CLI)
sqlite3 database/paytm_payments.db < sql_queries.sql

# 4. Run the reconciliation engine (prints the 4 discrepancy counts)
python3 reconcile.py

# 5. Generate the dashboard chart images (writes into dashboard/)
python3 dashboard.py
```

`workbook/merchant_workbook.xlsx` is a committed artifact (built in Google Sheets and exported to
`.xlsx`) — open it directly, no script builds it.

## Part A — Excel/Sheets merchant workbook (`workbook/merchant_workbook.xlsx`)

Built in Google Sheets, exported as `.xlsx`. Sheets:

- **Merchants** — raw `merchants.csv` (40 rows).
- **Transaction** — raw `ledger.csv` (547 rows) plus 6 computed columns:
  - `merchant_name` / `category` / `region` (I–K): `=IFERROR(VLOOKUP(C2, Merchants!$A$2:$D$41, n, FALSE), "Merchant not found")` — fixed absolute range, wrapped in `IFERROR` so an unmatched `merchant_id` shows `"Merchant not found"` instead of `#N/A`.
  - `MDR Fee %` (L): `=HLOOKUP(F2, Fee_Lookup!$B$1:$E$2, 2, FALSE)` against the horizontal fee-tier table on the **Fee_Lookup** sheet.
  - `transaction_date` (M): `=INT(D2)` — the date part of the timestamp, used as the grouping key for the classification rule.
  - `classification` (N): the nested `IF/AND` rule (documented below).
- **Fee_Lookup** — the HLOOKUP source table, one row per payment method, illustrative MDR-style fee percentages I chose to reflect the real-world cost ordering of each rail (cards costliest, UPI cheapest):

  | Payment Method | UPI  | Wallet | Card | Netbanking |
  |---|---|---|---|---|
  | MDR Fee % | 0.20% | 0.50% | 1.00% | 0.75% |

- **Merchant_Summary** — the pivot table: total `amount_inr` and transaction count by `merchant_id` × `status`, plus, for 5 merchants, a side-by-side comparison of **unique days transacted** (`COUNTUNIQUE` over the `transaction_date` column, filtered to that merchant) against **total transaction count** (`COUNTIF`) — this exposes merchants who transact often on few distinct days (concentrated activity) vs. merchants spread evenly across the 30-day window.
- **Daily_Pivot** — supporting pivot table used to compute each merchant's per-day transaction total, which feeds the classification rule in column N.

**Classification rule (documented, exact):** a transaction is labeled `"High-Value Merchant Day"` when
`AND(merchant's total amount_inr for that calendar day > INR 5,000, merchant's region = "East")`,
i.e. `=IF(AND(SUMIFS($E$2:$E$548,$C$2:$C$548,C2,$M$2:$M$548,M2)>5000, K2 == "East"), "High-Value Merchant Day", "")`.
I used the ledger's own `region` column (rather than re-deriving it) since it's already pulled in via
the VLOOKUP in column K. Non-matching rows are left blank rather than labeled, to keep the flag visually
scannable in a 547-row sheet.

## Part B — SQL fraud-pattern detection (`create_database.py`, `sql_queries.sql`)

`create_database.py` loads the 3 CSVs into `database/paytm_payments.db` with a normalized schema:

- `merchants(merchant_id PK, merchant_name, category, region)`
- `users(user_id PK, signup_date)`
- `transactions(transaction_id PK, user_id FK → users, merchant_id FK → merchants, transaction_time, amount_inr, payment_method, status, risk_score)`

`sql_queries.sql` has 7 queries, collectively covering every required clause and both join types:

1. **Chargeback impact** — `COUNT`/`SUM` aggregate: chargeback count, unique users affected, total chargeback amount.
2. **Burner-account fraud** (`INNER JOIN`, `WHERE`, `ORDER BY`) — the exact age-boundary condition `0 <= (transaction_time - signup_date).days < 30` via `julianday()` difference, restricted to `status = 'chargeback'`. Surfaces **all 15** seeded burner rows (verified: `SELECT COUNT(*)` on this query returns 15).
3. **Velocity attacks** (`GROUP BY`/`HAVING`, `ORDER BY`) — buckets `transaction_time` into a 10-minute floor (`(unix_ts / 600) * 600`) per `user_id`, keeping groups with `COUNT(*) >= 3`. Surfaces **all 8** seeded clusters (verified: query returns 8 qualifying `(user_id, bucket)` groups, matching the 8 seeded victim/cluster-start pairs).
4. **High-risk transactions** (`SELECT DISTINCT`, `WHERE`, `ORDER BY`, `LIMIT`) — top 10 transactions with `risk_score >= 90`.
5. **High-volume merchants** (`GROUP BY`/`HAVING`) — merchants with 15+ transactions, with total GMV.
6. **Merchant transaction coverage** (`LEFT JOIN`) — every merchant, including any with zero transactions, joined to their aggregate transaction stats via `COALESCE`.
7. **High-risk chargebacks with merchant context** (`INNER JOIN`, `WHERE`, `ORDER BY`, `LIMIT`) — chargebacks with `risk_score >= 70`, joined to merchant name/category/region.

Run with `sqlite3 database/paytm_payments.db < sql_queries.sql`, or open the `.db` file in any SQLite client (DB Browser for SQLite, etc.) to execute interactively.

## Part C — Python payment reconciliation (`reconcile.py`)

`reconcile_payments(ledger_df, gateway_df)` returns 4 DataFrames using set operations on
`transaction_id` (missing/extra) and `pd.merge` on the common IDs (amount/status mismatches, the
latter carrying a computed `amount_difference` column).

Running it against the committed `data/ledger.csv` (547 rows) vs. `data/gateway_export.csv`:

| Discrepancy category | Count | Rate of 547 | Injected rate |
|---|---|---|---|
| Missing in gateway | 27 | 4.9% | ~5% |
| Extra in gateway | 10 | 1.8% | ~2% |
| Amount mismatches | 16 | 2.9% | ~3% |
| Status mismatches | 9 | 1.6% | ~2% |

All four are consistent with the `generate_data.py` injection rates (small deviations are expected
since `np.random.choice(..., replace=False)` draws exact row counts off `int(0.0X * n)` of the
*pre-injection* 547-row ledger, and the extra/status steps operate on the post-drop/post-append
gateway frame).

## Part D — Four-layer analytics dashboard (`dashboard.py`)

Chart images are saved to `dashboard/`. Scorecard definitions follow the brief exactly: `match_rate`
requires identical `amount_inr` **and** identical `status` on transactions present in both files
(missing/extra/mismatched rows all count as not-matched); `chargeback_ratio` is count-based
(`chargeback rows / all rows`), computed platform-wide for the headline and per-merchant for the
details-layer flag.

**Headline (`headline.png`)** — Total GMV **INR 3,82,603**, success rate **85.56%**, reconciliation
match rate **90.49%**, chargeback ratio **5.12%**. *Interpretation:* success rate looks healthy at a
glance, but the chargeback ratio of ~5% is well above a normal payments-industry baseline (typically
under 1%) — this is expected here since the seed data deliberately over-injects burner-account and
velocity-attack fraud, and it's the headline signal that should trigger drill-down into Parts B/C
rather than a real-world red flag.

**Trends (`trends.png`)** — daily GMV (line, left axis) and daily chargeback count (line, right axis)
over the 30-day window. *Interpretation:* GMV fluctuates day to day with no strong trend, consistent
with uniformly-random transaction timing in the generator, while chargeback spikes cluster toward the
back half of the window — a direct artifact of the burner-account injection logic, which only places
fraud transactions between day 10 and day 29 of the window.

**Breakdown (`breakdown.png`)** — GMV by `payment_method` and by `category`, as adjacent bars.
*Interpretation:* UPI dominates GMV by volume share (55% transaction-method weighting in the
generator), while Card carries disproportionate value given its role in every injected burner and
velocity-attack row; category GMV is comparatively flat since category is assigned independently of
amount or fraud injection.

**Details (`details.png`)** — top 10 merchants by transaction count, with a `chargeback_ratio > 1%`
flag column (`"HIGH CHARGEBACK"`), rendered as a saved table image rather than a live DataFrame.
*Interpretation:* because burner-account and velocity-attack fraud is assigned to random merchants
rather than concentrated on a few, most top-10-by-volume merchants sit at a low, unflagged chargeback
ratio — the merchants worth investigating are typically smaller-volume ones that happened to receive
a fraud transaction, which is why this table is best paired with Part B's SQL fraud queries rather
than read alone.

## Design decisions summary

- **Fee tiers** (HLOOKUP source): illustrative MDR-style percentages ordered by real-world cost —
  UPI 0.20% < Wallet 0.50% < Netbanking 0.75% < Card 1.00%.
- **Classification cutoff**: `> INR 5,000` merchant-day total and `region != "East"`, using the
  brief's own stated example rule as-is (no deviation, so no alternate cutoff needed).
- **SQL age boundary**: `julianday` difference, `>= 0` and `< 30`, matching the brief's explicit
  boundary spec exactly.
- **Chart choice**: matplotlib for all 4 layers (single dependency, deterministic, easy to save as
  static PNGs — no live BI tool required for grading).
