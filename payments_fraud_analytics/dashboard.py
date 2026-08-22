import os
import pandas as pd
import matplotlib.pyplot as plt


os.makedirs("dashboard", exist_ok=True)

# -----------------------------
# Load data
# -----------------------------
ledger = pd.read_csv("data/ledger.csv")
gateway = pd.read_csv("data/gateway_export.csv")
merchants = pd.read_csv("data/merchants.csv")

ledger["transaction_time"] = pd.to_datetime(ledger["transaction_time"])
gateway["transaction_time"] = pd.to_datetime(gateway["transaction_time"])

# Join merchant information
ledger = ledger.merge(
    merchants[["merchant_id", "merchant_name", "category", "region"]],
    on="merchant_id",
    how="left"
)

# -----------------------------
# Headline metrics
# -----------------------------

total_gmv = ledger["amount_inr"].sum()

success_rate = (
    (ledger["status"] == "captured").sum()
    / len(ledger)
) * 100

ledger_common = ledger[
    ledger["transaction_id"].isin(gateway["transaction_id"])
]

gateway_common = gateway[
    gateway["transaction_id"].isin(ledger["transaction_id"])
]

comparison = pd.merge(
    ledger_common[["transaction_id", "amount_inr", "status"]],
    gateway_common[["transaction_id", "amount_inr", "status"]],
    on="transaction_id",
    suffixes=("_ledger", "_gateway")
)

matched = (
    (comparison["amount_inr_ledger"] == comparison["amount_inr_gateway"])
    & (comparison["status_ledger"] == comparison["status_gateway"])
).sum()

match_rate = (matched / len(ledger)) * 100

chargeback_ratio = (
    (ledger["status"] == "chargeback").sum()
    / len(ledger)
) * 100


# -----------------------------
# Headline layer
# -----------------------------

fig, ax = plt.subplots(figsize=(12, 5))
ax.axis("off")

metrics = [
    ("Total GMV", f"INR {total_gmv:,.0f}"),
    ("Success Rate", f"{success_rate:.2f}%"),
    ("Reconciliation Match Rate", f"{match_rate:.2f}%"),
    ("Chargeback Ratio", f"{chargeback_ratio:.2f}%"),
]

for i, (label, value) in enumerate(metrics):
    ax.text(
        0.125 + i * 0.25,
        0.55,
        value,
        ha="center",
        va="center",
        fontsize=20,
        fontweight="bold"
    )
    ax.text(
        0.125 + i * 0.25,
        0.30,
        label,
        ha="center",
        va="center",
        fontsize=11
    )

ax.set_title("Payments Analytics — Headline Metrics", fontsize=16)

plt.tight_layout()
plt.savefig("dashboard/headline.png", dpi=200, bbox_inches="tight")
plt.close()


# -----------------------------
# Trends layer
# -----------------------------

ledger["transaction_date"] = ledger["transaction_time"].dt.date

daily_gmv = (
    ledger.groupby("transaction_date")["amount_inr"]
    .sum()
)

daily_chargebacks = (
    ledger[ledger["status"] == "chargeback"]
    .groupby("transaction_date")
    .size()
)

all_dates = pd.date_range(
    ledger["transaction_time"].min().normalize(),
    ledger["transaction_time"].max().normalize()
).date

daily_gmv = daily_gmv.reindex(all_dates, fill_value=0)
daily_chargebacks = daily_chargebacks.reindex(all_dates, fill_value=0)

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    daily_gmv.index,
    daily_gmv.values,
    label="Daily GMV"
)

ax.set_xlabel("Date")
ax.set_ylabel("GMV (INR)")

ax2 = ax.twinx()

ax2.plot(
    daily_chargebacks.index,
    daily_chargebacks.values,
    label="Daily Chargebacks"
)

ax2.set_ylabel("Chargeback Count")

ax.set_title("Daily GMV and Chargeback Trend")
fig.autofmt_xdate()

plt.tight_layout()
plt.savefig("dashboard/trends.png", dpi=200, bbox_inches="tight")
plt.close()


# -----------------------------
# Breakdown layer
# -----------------------------

gmv_by_method = (
    ledger.groupby("payment_method")["amount_inr"]
    .sum()
    .sort_values(ascending=False)
)

gmv_by_category = (
    ledger.groupby("category")["amount_inr"]
    .sum()
    .sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(12, 6))

x = range(len(gmv_by_method))
ax.bar(
    [i - 0.2 for i in x],
    gmv_by_method.values,
    width=0.4,
    label="Payment Method"
)

# Category values displayed separately on same chart
category_positions = range(len(gmv_by_category))

ax.bar(
    [i + 0.2 for i in category_positions],
    gmv_by_category.values,
    width=0.4,
    label="Category"
)

ax.set_title("GMV Breakdown")
ax.set_ylabel("GMV (INR)")
ax.legend()

plt.tight_layout()
plt.savefig("dashboard/breakdown.png", dpi=200, bbox_inches="tight")
plt.close()


# -----------------------------
# Details layer
# -----------------------------

merchant_stats = (
    ledger.groupby(
        ["merchant_id", "merchant_name"],
        as_index=False
    )
    .agg(
        transaction_count=("transaction_id", "count"),
        total_gmv=("amount_inr", "sum"),
        chargeback_count=(
            "status",
            lambda x: (x == "chargeback").sum()
        )
    )
)

merchant_stats["chargeback_ratio"] = (
    merchant_stats["chargeback_count"]
    / merchant_stats["transaction_count"]
)

merchant_stats["flag"] = merchant_stats["chargeback_ratio"].apply(
    lambda x: "HIGH CHARGEBACK" if x > 0.01 else ""
)

top10 = (
    merchant_stats
    .sort_values("transaction_count", ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(14, 6))
ax.axis("off")

table_data = []

for _, row in top10.iterrows():
    table_data.append([
        int(row["merchant_id"]),
        row["merchant_name"],
        int(row["transaction_count"]),
        f"INR {row['total_gmv']:,.0f}",
        f"{row['chargeback_ratio']:.2%}",
        row["flag"]
    ])

table = ax.table(
    cellText=table_data,
    colLabels=[
        "Merchant ID",
        "Merchant",
        "Transactions",
        "GMV",
        "Chargeback Ratio",
        "Flag"
    ],
    loc="center",
    cellLoc="center"
)

table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1, 1.6)

ax.set_title(
    "Top 10 Merchants by Transaction Count",
    fontsize=15,
    pad=20
)

plt.tight_layout()
plt.savefig("dashboard/details.png", dpi=200, bbox_inches="tight")
plt.close()


print("Dashboard generated successfully.")
print(f"Total GMV: INR {total_gmv:,.0f}")
print(f"Success rate: {success_rate:.2f}%")
print(f"Reconciliation match rate: {match_rate:.2f}%")
print(f"Chargeback ratio: {chargeback_ratio:.2f}%")