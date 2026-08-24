from stock_universe import STOCK_UNIVERSE, RISK_FREE_RATE, MARKET_RETURN


def calculate_capm_return(beta):
    return RISK_FREE_RATE + beta * (MARKET_RETURN - RISK_FREE_RATE)


def build_debate(ticker):
    stock = STOCK_UNIVERSE[ticker]

    capm_return = calculate_capm_return(stock["beta"])
    variance = stock["std_dev"] ** 2

    if capm_return >= stock["analyst_expected_return"]:
        bull_case = (
            f"{ticker} has a CAPM expected return of "
            f"{capm_return:.2%}, which meets or exceeds the analyst "
            f"expected return of {stock['analyst_expected_return']:.2%}."
        )
    else:
        bull_case = (
            f"{ticker} has an analyst expected return of "
            f"{stock['analyst_expected_return']:.2%}, which is above "
            f"the CAPM estimate of {capm_return:.2%}."
        )

    bear_case = (
        f"{ticker} has a standard deviation of "
        f"{stock['std_dev']:.2%} and variance of "
        f"{variance:.4f}. Higher volatility increases the risk "
        f"that realized returns differ materially from expectations."
    )

    rebuttal = (
        f"The return case should therefore be considered together "
        f"with the volatility profile rather than evaluating expected "
        f"return in isolation."
    )

    if capm_return >= stock["analyst_expected_return"]:
        verdict = (
            f"{ticker}: Positive outlook — CAPM return meets or exceeds "
            f"the analyst expected return."
        )
    else:
        verdict = (
            f"{ticker}: Cautious outlook — analyst expected return "
            f"exceeds the CAPM estimate."
        )

    return {
        "ticker": ticker,
        "bull_case": bull_case,
        "bear_case": bear_case,
        "rebuttal": rebuttal,
        "verdict": verdict,
    }


if __name__ == "__main__":
    for ticker in STOCK_UNIVERSE:
        debate = build_debate(ticker)

        print(f"\n=== {ticker} ===")
        print("Bull:", debate["bull_case"])
        print("Bear:", debate["bear_case"])
        print("Rebuttal:", debate["rebuttal"])
        print("Verdict:", debate["verdict"])