import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    f1_score,
    recall_score,
    precision_score,
)


def load_data():
    applicants = pd.read_csv("data/credit_applicants.csv")
    behaviour = pd.read_csv("data/txn_behaviour.csv")

    return applicants, behaviour


def prepare_applicant_data(applicants):
    applicants = applicants.copy()

    applicants["is_thin_file"] = (
        applicants["credit_bureau_score"].isna().astype(int)
    )

    X = applicants.drop(columns=["default", "applicant_id"])
    y = applicants["default"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        stratify=y,
        random_state=42,
    )

    bureau_median = X_train["credit_bureau_score"].median()

    X_train = X_train.copy()
    X_test = X_test.copy()

    X_train["credit_bureau_score"] = X_train[
        "credit_bureau_score"
    ].fillna(bureau_median)

    X_test["credit_bureau_score"] = X_test[
        "credit_bureau_score"
    ].fillna(bureau_median)

    numeric_features = [
        "age",
        "monthly_income_inr",
        "existing_loans_count",
        "credit_utilization_ratio",
        "upi_monthly_inflow_inr",
        "bounced_payments_count",
        "credit_bureau_score",
        "is_thin_file",
    ]

    categorical_features = [
        "employment_type",
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                StandardScaler(),
                numeric_features,
            ),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features,
            ),
        ]
    )

    preprocessing_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor)
        ]
    )

    X_train_processed = preprocessing_pipeline.fit_transform(X_train)
    X_test_processed = preprocessing_pipeline.transform(X_test)

    return (
        X_train_processed,
        X_test_processed,
        y_train,
        y_test,
        preprocessing_pipeline,
    )


def train_models(X_train_processed, y_train):
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced",
        ),
    }

    for model in models.values():
        model.fit(X_train_processed, y_train)

    return models


def score_models(models, X_test_processed, y_test):
    results = []

    for model_name, model in models.items():
        y_pred = model.predict(X_test_processed)
        y_prob = model.predict_proba(X_test_processed)[:, 1]

        results.append(
            {
                "model": model_name,
                "roc_auc": roc_auc_score(y_test, y_prob),
                "pr_auc": average_precision_score(y_test, y_prob),
                "f1": f1_score(y_test, y_pred),
                "recall": recall_score(y_test, y_pred),
                "precision": precision_score(y_test, y_pred),
            }
        )

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        "results/model_comparison.csv",
        index=False,
    )

    return results_df


def create_risk_pricing_table():
    pricing_table = pd.DataFrame(
        {
            "risk_band": [
                "Low",
                "Medium",
                "High",
                "Very High",
            ],
            "default_probability_range": [
                "0% - 10%",
                "10% - 20%",
                "20% - 40%",
                "40%+",
            ],
            "interest_rate": [
                "10%",
                "14%",
                "18%",
                "24%",
            ],
        }
    )

    pricing_table.to_csv(
        "results/risk_pricing_table.csv",
        index=False,
    )

    return pricing_table


def create_test_risk_pricing(rf_model, X_test_processed):
    rf_test_prob = rf_model.predict_proba(
        X_test_processed
    )[:, 1]

    def assign_risk_band(probability):
        if probability < 0.10:
            return "Low"
        elif probability < 0.20:
            return "Medium"
        elif probability < 0.40:
            return "High"
        else:
            return "Very High"

    risk_bands = pd.DataFrame(
        {
            "predicted_default_probability": rf_test_prob
        }
    )

    risk_bands["risk_band"] = risk_bands[
        "predicted_default_probability"
    ].apply(assign_risk_band)

    risk_bands["interest_rate"] = risk_bands[
        "risk_band"
    ].map(
        {
            "Low": 0.10,
            "Medium": 0.14,
            "High": 0.18,
            "Very High": 0.24,
        }
    )

    risk_bands.to_csv(
        "results/test_risk_pricing.csv",
        index=False,
    )

    return risk_bands


def run_isolation_forest(behaviour):
    behaviour = behaviour.copy()

    behaviour["is_seeded_anomaly"] = (
        behaviour["txn_id"].str.startswith("BTXNA")
    ).astype(int)

    anomaly_features = [
        "txn_hour",
        "is_new_device",
        "txn_amount_inr",
    ]

    X_anomaly = behaviour[anomaly_features]

    isolation_forest = IsolationForest(
        contamination=0.05,
        random_state=42,
    )

    isolation_forest.fit(X_anomaly)

    behaviour["anomaly_flag"] = (
        isolation_forest.predict(X_anomaly) == -1
    ).astype(int)

    behaviour["anomaly_score"] = (
        -isolation_forest.decision_function(X_anomaly)
    )

    anomaly_recall = recall_score(
        behaviour["is_seeded_anomaly"],
        behaviour["anomaly_flag"],
    )

    return behaviour, anomaly_recall


def main():
    applicants, behaviour = load_data()

    print(f"Default rate: {applicants['default'].mean():.2%}")
    print(
        "Missing bureau score:",
        f"{applicants['credit_bureau_score'].isna().mean():.2%}",
    )

    (
        X_train_processed,
        X_test_processed,
        y_train,
        y_test,
        preprocessing_pipeline,
    ) = prepare_applicant_data(applicants)

    print("\nProcessed feature shapes:")
    print("Training:", X_train_processed.shape)
    print("Test:", X_test_processed.shape)

    models = train_models(
        X_train_processed,
        y_train,
    )

    results_df = score_models(
        models,
        X_test_processed,
        y_test,
    )

    print("\nModel comparison:")
    print(results_df.to_string(index=False))

    rf_model = models["Random Forest"]

    pricing_table = create_risk_pricing_table()

    print("\nRisk Pricing Table:")
    print(pricing_table.to_string(index=False))

    risk_bands = create_test_risk_pricing(
        rf_model,
        X_test_processed,
    )

    print("\nRisk band distribution:")
    print(risk_bands["risk_band"].value_counts())

    behaviour_with_scores, anomaly_recall = run_isolation_forest(
        behaviour
    )

    print("\nIsolation Forest:")
    print(
        "Anomalies detected:",
        behaviour_with_scores["anomaly_flag"].sum(),
    )
    print(
        "Seeded anomalies:",
        behaviour_with_scores["is_seeded_anomaly"].sum(),
    )
    print(
        "Anomaly recall:",
        f"{anomaly_recall:.4f}",
    )

    feature_names = preprocessing_pipeline.get_feature_names_out()

    feature_importance = pd.DataFrame(
        {
            "feature": feature_names,
            "importance": rf_model.feature_importances_,
        }
    ).sort_values(
        "importance",
        ascending=False,
    )

    print("\nRandom Forest Feature Importance:")
    print(feature_importance.to_string(index=False))


if __name__ == "__main__":
    main()