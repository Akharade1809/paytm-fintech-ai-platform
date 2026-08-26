# Part 3 — AI Advisory & Blockchain

AI-assisted investment advisory workflow: CAPM/variance analysis, investor-specific recommendations, mock-LLM advisory, disclosure extraction with SHA-256 integrity verification, bull/bear investment debate, and five-year DCF valuation with sensitivity analysis. Fully deterministic — reproducible from seed data without live market data or an external LLM.

## Project Structure

```text
ai_advisory_blockchain/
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
├── results/
│   ├── advisory_run.txt
│   ├── disclosure_extraction.txt
│   ├── debate_run.txt
│   └── dcf_run.txt
└── data/
```

## Reproduce

```bash
cd ai_advisory_blockchain
python advisory_engine.py                                       # CAPM, variance, recommendations
python disclosure_extractor.py                                  # extraction + SHA-256 verification
python disclosure_extractor.py | grep -c "verified=True"        # expect: 6
python debate_engine.py                                         # bull/bear/rebuttal/verdict
python dcf.py                                                    # DCF forecast + sensitivity
```

## Investor Profiles (`investor_profiles.py`)

| Investor | Risk Tolerance | Horizon | Investment Amount |
|---|---|---:|---:|
| INV01 | Conservative | 3 years | INR 200,000 |
| INV02 | Moderate | 7 years | INR 500,000 |
| INV03 | Aggressive | 12 years | INR 300,000 |
| INV04 | Moderate | 5 years | INR 800,000 |
| INV05 | Aggressive | 2 years | INR 150,000 |

## Stock Universe (`stock_universe.py`)

Market assumptions: risk-free rate 7.00%, market return 13.00%.

| Stock | Beta | Analyst Expected Return | Std. Dev. | CAPM Return | Variance |
|---|---:|---:|---:|---:|---:|
| PAYFIN | 1.35 | 16.00% | 28.00% | 15.10% | 0.0784 |
| PAYRETAIL | 0.85 | 11.00% | 17.00% | 12.10% | 0.0289 |
| PAYINFRA | 1.10 | 13.50% | 22.00% | 13.60% | 0.0484 |
| PAYGOLD | 0.20 | 8.00% | 12.00% | 8.20% | 0.0144 |
| PAYBOND | 0.05 | 6.50% | 4.00% | 7.30% | 0.0016 |
| PAYTECH | 1.55 | 19.00% | 34.00% | 16.30% | 0.1156 |

`CAPM = Risk-free rate + Beta × (Market return − Risk-free rate)`; `Variance = Std. Dev.²`

## Advisory Engine (`advisory_engine.py`)

Runs in deterministic `MOCK_LLM` mode — no API key or external model required. Recommendations are risk-policy filtered, then ranked by CAPM expected return (descending).

**Risk policy:**

| Risk Tolerance | Max Variance | Min Horizon |
|---|---:|---:|
| Conservative | 0.03 | 3 years |
| Moderate | 0.06 | 5 years |
| Aggressive | 0.12 | 2 years |

**Recommendations:**

| Investor | Profile | Recommended Stocks |
|---|---|---|
| INV01 | Conservative, 3y, INR 200,000 | PAYRETAIL, PAYGOLD, PAYBOND |
| INV02 | Moderate, 7y, INR 500,000 | PAYINFRA, PAYRETAIL, PAYGOLD, PAYBOND |
| INV03 | Aggressive, 12y, INR 300,000 | PAYTECH, PAYFIN, PAYINFRA, PAYRETAIL, PAYGOLD, PAYBOND |
| INV04 | Moderate, 5y, INR 800,000 | PAYINFRA, PAYRETAIL, PAYGOLD, PAYBOND |
| INV05 | Aggressive, 2y, INR 150,000 | PAYTECH, PAYFIN, PAYINFRA, PAYRETAIL, PAYGOLD, PAYBOND |

Recorded output: `results/advisory_run.txt`

## Disclosure Extraction & Integrity (`disclosure_extractor.py`, `disclosure_ledger.py`)

Six deterministic disclosure snippets (`disclosure_snippets.py`) are classified, then hashed with SHA-256. Each record stores `disclosure_type`, `source`, `sha256`, `verified`; verification recomputes the hash from source text and compares it to the stored value.

| Document | Disclosure Type |
|---|---|
| doc_01 | input_cost_assumption |
| doc_02 | litigation |
| doc_03 | customer_concentration |
| doc_04 | demand_macro_uncertainty |
| doc_05 | capex |
| doc_06 | regulatory_compliance |

| Metric | Result |
|---|---:|
| Disclosures extracted | 6 |
| Hashes generated | 6 |
| Records verified | 6 |
| Verification success rate | 100% |

Recorded output: `results/disclosure_extraction.txt`

## Investment Debate (`debate_engine.py`)

Each stock gets a bull case (CAPM vs. analyst expected return), bear case (volatility), rebuttal (return weighed against volatility), and final verdict — **Positive** when CAPM return ≥ analyst expected return, else **Cautious**.

| Stock | Final Verdict |
|---|---|
| PAYFIN | Cautious |
| PAYRETAIL | Positive |
| PAYINFRA | Positive |
| PAYGOLD | Positive |
| PAYBOND | Positive |
| PAYTECH | Cautious |

Recorded output: `results/debate_run.txt`

## DCF Valuation (`dcf.py`)

**Assumptions:**

| Assumption | Value |
|---|---:|
| Base revenue | INR 100,000,000 |
| Revenue growth | 10% |
| EBIT margin | 15% |
| Tax rate | 25% |
| D&A | INR 5,000,000 |
| Capex | INR 7,000,000 |
| Change in NWC | INR 2,000,000 |
| WACC | 10% |
| Terminal growth | 3% |
| Forecast period | 5 years |

**Five-year forecast:**

| Year | Revenue | FCF | PV of FCF |
|---:|---:|---:|---:|
| 1 | INR 110,000,000 | INR 8,375,000 | INR 7,613,636 |
| 2 | INR 121,000,000 | INR 9,612,500 | INR 7,944,215 |
| 3 | INR 133,100,000 | INR 10,973,750 | INR 8,244,741 |
| 4 | INR 146,410,000 | INR 12,471,125 | INR 8,517,946 |
| 5 | INR 161,051,000 | INR 14,118,238 | INR 8,766,315 |

**Base-case valuation:**

| Metric | Value |
|---|---:|
| PV of forecast FCF | INR 41,086,853 |
| Terminal value | INR 207,739,780 |
| PV of terminal value | INR 128,990,059 |
| Enterprise value | INR 170,076,912 |

Terminal value uses perpetual growth: `TV = Terminal Year FCF × (1 + g) / (WACC − g)`

Recorded output: `results/dcf_run.txt`

### Sensitivity Analysis

Enterprise value across WACC {8%, 9%, 10%, 11%, 12%} and terminal growth {2%, 3%, 4%}:

| Terminal Growth | WACC 8% | WACC 9% | WACC 10% | WACC 11% | WACC 12% |
|---|---:|---:|---:|---:|---:|
| 2% | INR 206.83M | INR 175.96M | INR 152.86M | INR 134.92M | INR 120.60M |
| 3% | INR 241.42M | INR 199.78M | INR 170.08M | INR 147.84M | INR 130.57M |
| 4% | INR 293.31M | INR 233.12M | INR 193.04M | INR 164.44M | INR 143.03M |

Base case (WACC 10%, terminal growth 3%) = INR 170,076,912. Higher WACC lowers enterprise value; higher terminal growth raises it.

## Key Results

| Metric | Result |
|---|---:|
| Investor profiles | 5 |
| Stocks | 6 |
| Disclosure snippets | 6 |
| Disclosures verified | 6 / 6 (100%) |
| Debate outputs | 6 |
| DCF forecast period | 5 years |
| Base WACC / terminal growth | 10% / 3% |
| Enterprise value (base case) | INR 170,076,912 |

## Design Decisions

- **Deterministic advisory** — recommendations use supplied investor profiles and stock metrics, not live market data.
- **MOCK_LLM** — advisory narrative is deterministic, so the project runs without an external API.
- **Disclosure integrity** — SHA-256 hashing makes disclosure records tamper-evident and independently verifiable.
- **Debate** — generated from deterministic financial metrics via a consistent bull/bear/rebuttal/verdict structure.
- **DCF** — explicit assumptions make forecast, terminal value, enterprise value, and sensitivity fully reproducible.

## Submission Artifacts

```text
ai_advisory_blockchain/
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
├── results/
│   ├── advisory_run.txt
│   ├── disclosure_extraction.txt
│   ├── debate_run.txt
│   └── dcf_run.txt
└── data/
```
