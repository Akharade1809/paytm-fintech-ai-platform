## Advisory Policy

Investor recommendations are generated deterministically from risk
tolerance and investment horizon.

- Conservative: maximum variance 0.03, minimum horizon 3 years.
- Moderate: maximum variance 0.06, minimum horizon 5 years.
- Aggressive: maximum variance 0.12, minimum horizon 2 years.

Eligible stocks are ranked by CAPM expected return in descending order.

## Investor Advisory

The advisory engine uses deterministic CAPM and variance calculations
from the supplied stock universe and investor profiles.

The advisory layer runs in `MOCK_LLM` mode so that the output is
deterministic and reproducible without requiring an external LLM API.

Five investor advisory outputs are recorded in:

`results/advisory_run.txt`

### CAPM Assumptions

- Risk-free rate: 7%
- Market return: 13%

### Investor Risk Policy

- Conservative: maximum variance 0.03, minimum horizon 3 years
- Moderate: maximum variance 0.06, minimum horizon 5 years
- Aggressive: maximum variance 0.12, minimum horizon 2 years

Eligible stocks are ranked by CAPM expected return.

## Blockchain-Ready Disclosure Extraction

The disclosure workflow uses deterministic rule-based extraction over the
six supplied disclosure snippets.

| Document | Extracted Category |
|---|---|
| doc_01 | input_cost_assumption |
| doc_02 | litigation |
| doc_03 | customer_concentration |
| doc_04 | demand_macro_uncertainty |
| doc_05 | capex |
| doc_06 | regulatory_compliance |

The recorded extraction output is stored in:

`results/disclosure_extraction.txt`

## Disclosure Integrity Verification

Each extracted disclosure is converted into a deterministic record
containing the disclosure category, source text, and SHA-256 hash.

The hash is recomputed during verification and compared with the stored
hash. All six supplied disclosure records successfully passed verification.

| Metric | Result |
|---|---:|
| Disclosures extracted | 6 |
| Hashes generated | 6 |
| Records verified | 6 |
| Verification success rate | 100% |

The recorded output is stored in:

`results/disclosure_extraction.txt`