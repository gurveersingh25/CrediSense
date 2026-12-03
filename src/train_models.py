
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    mean_absolute_error,
    r2_score,
    classification_report,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# --------------------------------------------------
# 1. Project paths and dataset
# --------------------------------------------------
project_dir = Path(__file__).resolve().parent.parent
data_file = project_dir / "data" / "mudra_loans_sample_1000.csv"
output_dir = project_dir / "outputs"

metrics_file = output_dir / "model_metrics.csv"
predictions_file = output_dir / "model_predictions.csv"
importance_file = output_dir / "feature_importance.csv"

if not data_file.exists():
    raise FileNotFoundError(f"Dataset not found: {data_file}")

df = pd.read_csv(data_file)

if df.empty:
    raise ValueError("The dataset is empty.")

if "default" not in df.columns:
    raise ValueError("Required target column 'default' is missing.")

df = df.dropna(subset=["default"]).copy()
df["default"] = pd.to_numeric(
    df["default"], errors="raise"
).astype(int)

if not set(df["default"].unique()).issubset({0, 1}):
    raise ValueError("The 'default' target must contain only 0 and 1.")

if df["default"].nunique() != 2:
    raise ValueError("Both default classes (0 and 1) are required.")

print("Dataset rows used:", len(df))
print("\nTarget distribution:")
print(df["default"].value_counts().sort_index())


# --------------------------------------------------
# 2. Separate target and exclude identifiers/leakage
# --------------------------------------------------
target = "default"

excluded_columns = [
    "default",
    "id",
    "borrower_name",
    "primary_loan_digit",
    "date_of_disbursement",
    "commitment_date",
    "guaranteed_approved_loan",
    "chargedoff_amount",
    "gross_amount_balance",
    "loan_approved_gross",
    "gross_amount_disbursed",
]

X = df.drop(columns=excluded_columns, errors="ignore")
y = df[target]

if X.shape[1] == 0:
    raise ValueError("No input features remain after exclusions.")

class_counts = y.value_counts()

if class_counts.min() < 2:
    raise ValueError("Each target class needs at least two records.")


# --------------------------------------------------
# 3. Identify feature types
# --------------------------------------------------
numeric_columns = X.select_dtypes(
    include="number"
).columns.tolist()

categorical_columns = X.select_dtypes(
    exclude="number"
).columns.tolist()

print("\nNumeric features:", len(numeric_columns))
print("Categorical features:", len(categorical_columns))


# --------------------------------------------------
# 4. Preprocessing pipelines
# --------------------------------------------------
transformers = []

if numeric_columns:
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    transformers.append(
        ("numeric", numeric_pipeline, numeric_columns)
    )

if categorical_columns:
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    transformers.append(
        ("categorical", categorical_pipeline, categorical_columns)
    )

preprocessor = ColumnTransformer(
    transformers=transformers
)


# --------------------------------------------------
# 5. Train/test split
# --------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# --------------------------------------------------
# 6. Define classification models
# --------------------------------------------------
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        random_state=42,
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    ),
}


# --------------------------------------------------
# 7. Train, predict and evaluate
# --------------------------------------------------
results = []
prediction_data = []
feature_importance_data = []

for name, model in models.items():

    print(f"\n{'=' * 55}")
    print(name)
    print("=" * 55)

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model),
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    fitted_model = pipeline.named_steps["model"]
    probabilities_all = pipeline.predict_proba(X_test)

    # Find the probability column corresponding to class 1.
    positive_class_index = list(
        fitted_model.classes_
    ).index(1)

    probabilities = probabilities_all[:, positive_class_index]

    # Classification metrics
    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, zero_division=0
    )
    recall = recall_score(
        y_test, predictions, zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, zero_division=0
    )
    roc_auc = roc_auc_score(y_test, probabilities)

    # Supplementary metrics
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    metrics = {
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1,
        "ROC-AUC": roc_auc,
        "MAE": mae,
        "R2 Score": r2,
    }

    results.append(metrics)

    for metric_name, value in metrics.items():
        if metric_name != "Model":
            print(f"{metric_name}: {value:.4f}")

    print("\nClassification report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0,
        )
    )

    # Save actual labels and predictions for both models.
    for actual, predicted, probability in zip(
        y_test.to_numpy(),
        predictions,
        probabilities,
    ):
        prediction_data.append({
            "Model": name,
            "Actual": int(actual),
            "Predicted": int(predicted),
            "Default_Probability": float(probability),
        })

    # Extract feature importance from Random Forest.
    if name == "Random Forest":

        transformed_feature_names = (
            pipeline.named_steps[
                "preprocessor"
            ].get_feature_names_out()
        )

        importances = fitted_model.feature_importances_

        if len(transformed_feature_names) != len(importances):
            raise ValueError(
                "Feature names and importance values do not match."
            )

        for feature, importance in zip(
            transformed_feature_names,
            importances,
        ):
            feature_importance_data.append({
                "Feature": feature,
                "Importance": float(importance),
            })


# --------------------------------------------------
# 8. Save metrics, predictions and feature importance
# --------------------------------------------------
output_dir.mkdir(parents=True, exist_ok=True)

results_df = pd.DataFrame(results)
results_df.to_csv(metrics_file, index=False)

predictions_df = pd.DataFrame(prediction_data)
predictions_df.to_csv(predictions_file, index=False)

importance_df = pd.DataFrame(feature_importance_data)

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False,
)

importance_df.to_csv(importance_file, index=False)

print("\nMODEL COMPARISON")
print(results_df.round(4).to_string(index=False))

print("\nSaved files:")
print(metrics_file)
print(predictions_file)
print(importance_file)

print(
    "\nNote: MAE and R2 Score are supplementary regression-style "
    "metrics applied to binary predictions. Classification metrics "
    "are the primary evaluation measures."
)
