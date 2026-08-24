import pandas as pd

BASE_REVENUE = 100_000_000
GROWTH_RATE = 0.10
EBIT_MARGIN = 0.15
TAX_RATE = 0.25
D_AND_A = 5_000_000
CAPEX = 7_000_000
CHANGE_IN_NWC = 2_000_000

WACC = 0.10
TERMINAL_GROWTH = 0.03
FORECAST_YEARS = 5

def forecast_fcf():
    forecast = []

    revenue = BASE_REVENUE

    for year in range(1, FORECAST_YEARS + 1):
        revenue *= (1 + GROWTH_RATE)

        ebit = revenue * EBIT_MARGIN
        taxes = ebit * TAX_RATE
        nopat = ebit - taxes

        fcf = nopat + D_AND_A - CAPEX - CHANGE_IN_NWC

        forecast.append({
            "year": year,
            "revenue": revenue,
            "ebit": ebit,
            "taxes": taxes,
            "nopat": nopat,
            "fcf": fcf,
        })

    return forecast

def calculate_dcf(forecast):
    present_value_fcf = 0

    for row in forecast:
        year = row["year"]

        row["discount_factor"] = 1 / (
            (1 + WACC) ** year
        )

        row["pv_fcf"] = (
            row["fcf"] *
            row["discount_factor"]
        )

        present_value_fcf += row["pv_fcf"]

    terminal_fcf = forecast[-1]["fcf"] * (
        1 + TERMINAL_GROWTH
    )

    terminal_value = terminal_fcf / (
        WACC - TERMINAL_GROWTH
    )

    terminal_pv = terminal_value / (
        (1 + WACC) ** FORECAST_YEARS
    )

    enterprise_value = (
        present_value_fcf +
        terminal_pv
    )

    return (
        present_value_fcf,
        terminal_value,
        terminal_pv,
        enterprise_value,
    )

def sensitivity_analysis(forecast):
    wacc_values = [0.08, 0.09, 0.10, 0.11, 0.12]
    terminal_growth_values = [0.02, 0.03, 0.04]

    results = []

    for terminal_growth in terminal_growth_values:
        row = {
            "terminal_growth": terminal_growth
        }

        for wacc in wacc_values:
            pv_fcf = sum(
                item["fcf"] / ((1 + wacc) ** item["year"])
                for item in forecast
            )

            terminal_fcf = forecast[-1]["fcf"] * (
                1 + terminal_growth
            )

            terminal_value = terminal_fcf / (
                wacc - terminal_growth
            )

            terminal_pv = terminal_value / (
                (1 + wacc) ** FORECAST_YEARS
            )

            enterprise_value = pv_fcf + terminal_pv

            row[f"WACC_{wacc:.0%}"] = enterprise_value

        results.append(row)

    return pd.DataFrame(results)

if __name__ == "__main__":
    forecast = forecast_fcf()

    (
        pv_fcf,
        terminal_value,
        terminal_pv,
        enterprise_value,
    ) = calculate_dcf(forecast)

    print("DCF Forecast")

    for row in forecast:
        print(
            f"Year {row['year']} | "
            f"Revenue: INR {row['revenue']:,.0f} | "
            f"FCF: INR {row['fcf']:,.0f} | "
            f"PV FCF: INR {row['pv_fcf']:,.0f}"
        )

    print("\nDCF Valuation")
    print(f"PV of forecast FCF: INR {pv_fcf:,.0f}")
    print(f"Terminal value: INR {terminal_value:,.0f}")
    print(f"PV of terminal value: INR {terminal_pv:,.0f}")
    print(f"Enterprise value: INR {enterprise_value:,.0f}")

    sensitivity = sensitivity_analysis(forecast)

    print("\nDCF Sensitivity Analysis")
    print(sensitivity.to_string(index=False))