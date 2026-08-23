import pandas as pd
from sklearn.model_selection import train_test_split

applicants = pd.read_csv("data/credit_applicants.csv")

default_rate = applicants["default"].mean()
missing_bureau = applicants["credit_bureau_score"].isna().sum()
missing_bureau_pct = applicants["credit_bureau_score"].isna().mean() * 100

applicants["is_thin_file"] = (
    applicants["credit_bureau_score"].isna().astype(int)
)

print(f"Default rate: {default_rate:.2%}")
print(f"Missing credit_bureau_score: {missing_bureau_pct:.2f}%")
print(f"Thin-file applicants: {applicants['is_thin_file'].sum()}")

print("\nThin-file distribution:")
print(applicants["is_thin_file"].value_counts())

X = applicants.drop(columns=["default"])
y = applicants["default"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)

print("\nSplit sizes:")
print("Training rows:", len(X_train))
print("Test rows:", len(X_test))

print("\nDefault rates:")
print(f"Training: {y_train.mean():.2%}")
print(f"Test: {y_test.mean():.2%}")

# Training-only median imputation for credit_bureau_score
bureau_median = X_train["credit_bureau_score"].median()

X_train["credit_bureau_score"] = X_train["credit_bureau_score"].fillna(
    bureau_median
)

X_test["credit_bureau_score"] = X_test["credit_bureau_score"].fillna(
    bureau_median
)

print("\nTraining-only bureau-score median:")
print(bureau_median)

print(
    "Missing bureau scores after imputation — "
    f"train: {X_train['credit_bureau_score'].isna().sum()}, "
    f"test: {X_test['credit_bureau_score'].isna().sum()}"
)