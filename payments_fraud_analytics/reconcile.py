import pandas as pd


def reconcile_payments(ledger_df, gateway_df):
    ledger_ids = set(ledger_df["transaction_id"])
    gateway_ids = set(gateway_df["transaction_id"])

    # 1. Transactions present in ledger but missing from gateway
    missing_in_gateway_ids = ledger_ids - gateway_ids
    missing_in_gateway = ledger_df[
        ledger_df["transaction_id"].isin(missing_in_gateway_ids)
    ].copy()

    # 2. Transactions present in gateway but missing from ledger
    extra_in_gateway_ids = gateway_ids - ledger_ids
    extra_in_gateway = gateway_df[
        gateway_df["transaction_id"].isin(extra_in_gateway_ids)
    ].copy()

    # Transactions present in both files
    common_ids = ledger_ids & gateway_ids

    ledger_common = ledger_df[
        ledger_df["transaction_id"].isin(common_ids)
    ].copy()

    gateway_common = gateway_df[
        gateway_df["transaction_id"].isin(common_ids)
    ].copy()

    # 3. Amount mismatches
    amount_comparison = pd.merge(
        ledger_common[
            ["transaction_id", "amount_inr"]
        ],
        gateway_common[
            ["transaction_id", "amount_inr"]
        ],
        on="transaction_id",
        suffixes=("_ledger", "_gateway")
    )

    amount_mismatches = amount_comparison[
        amount_comparison["amount_inr_ledger"]
        != amount_comparison["amount_inr_gateway"]
    ].copy()

    amount_mismatches["amount_difference"] = (
        amount_mismatches["amount_inr_gateway"]
        - amount_mismatches["amount_inr_ledger"]
    )

    # 4. Status mismatches
    status_comparison = pd.merge(
        ledger_common[
            ["transaction_id", "status"]
        ],
        gateway_common[
            ["transaction_id", "status"]
        ],
        on="transaction_id",
        suffixes=("_ledger", "_gateway")
    )

    status_mismatches = status_comparison[
        status_comparison["status_ledger"]
        != status_comparison["status_gateway"]
    ].copy()

    return (
        missing_in_gateway,
        extra_in_gateway,
        amount_mismatches,
        status_mismatches,
    )


if __name__ == "__main__":
    ledger = pd.read_csv("data/ledger.csv")
    gateway = pd.read_csv("data/gateway_export.csv")

    (
        missing_in_gateway,
        extra_in_gateway,
        amount_mismatches,
        status_mismatches,
    ) = reconcile_payments(ledger, gateway)

    print("Missing from gateway:", len(missing_in_gateway))
    print("Extra in gateway:", len(extra_in_gateway))
    print("Amount mismatches:", len(amount_mismatches))
    print("Status mismatches:", len(status_mismatches))