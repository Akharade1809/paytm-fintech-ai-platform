def generate_advisory(investor, recommendations):
    investor_id = investor["investor_id"]
    risk_tolerance = investor["risk_tolerance"]
    horizon = investor["horizon_years"]
    amount = investor["investment_amount_inr"]

    tickers = [stock["ticker"] for stock in recommendations]

    return (
        f"Investor {investor_id}: {risk_tolerance} risk tolerance, "
        f"{horizon}-year horizon, investment amount INR {amount:,}. "
        f"Based on the deterministic risk and return analysis, "
        f"the recommended stocks are: {', '.join(tickers)}. "
        f"This recommendation is generated in MOCK_LLM mode from the "
        f"provided investor profile and stock metrics."
    )