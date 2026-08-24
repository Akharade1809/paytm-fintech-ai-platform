from stock_universe import STOCK_UNIVERSE, RISK_FREE_RATE, MARKET_RETURN
from mock_llm import generate_advisory


def calculate_capm_return(beta):
    """
    CAPM expected return:
    Rf + beta * (Rm - Rf)
    """
    return RISK_FREE_RATE + beta * (
        MARKET_RETURN - RISK_FREE_RATE
    )


def calculate_stock_metrics():
    results = []

    for ticker, data in STOCK_UNIVERSE.items():
        expected_return = calculate_capm_return(data["beta"])
        variance = data["std_dev"] ** 2

        results.append({
            "ticker": ticker,
            "beta": data["beta"],
            "analyst_expected_return": data["analyst_expected_return"],
            "capm_expected_return": expected_return,
            "std_dev": data["std_dev"],
            "variance": variance,
        })

    return results

from investor_profiles import INVESTOR_PROFILES


def recommend_stocks_for_investor(investor, stock_metrics):
    risk_tolerance = investor["risk_tolerance"]
    horizon = investor["horizon_years"]

    if risk_tolerance == "Conservative":
        max_variance = 0.03
        min_horizon = 3

    elif risk_tolerance == "Moderate":
        max_variance = 0.06
        min_horizon = 5

    else:
        max_variance = 0.12
        min_horizon = 2

    if horizon < min_horizon:
        return []

    eligible = [
        stock
        for stock in stock_metrics
        if stock["variance"] <= max_variance
    ]

    eligible.sort(
        key=lambda stock: stock["capm_expected_return"],
        reverse=True,
    )

    return eligible
if __name__ == "__main__":
    metrics = calculate_stock_metrics()

    print("Stock Metrics")

    for stock in metrics:
        print(
            f"{stock['ticker']} | "
            f"CAPM: {stock['capm_expected_return']:.4f} | "
            f"Variance: {stock['variance']:.4f}"
        )

    print("\nInvestor Advisory Outputs")

    for investor in INVESTOR_PROFILES:
        recommendations = recommend_stocks_for_investor(
            investor,
            metrics,
        )

        advisory = generate_advisory(
            investor,
            recommendations,
        )

        print("\n" + advisory)