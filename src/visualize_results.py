
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, roc_curve


# --------------------------------------------------
# 1. Project paths and input files
# --------------------------------------------------
project_dir = Path(__file__).resolve().parent.parent
data_file = project_dir / "data" / "mudra_loans_sample_1000.csv"
metrics_file = project_dir / "outputs" / "model_metrics.csv"
predictions_file = project_dir / "outputs" / "model_predictions.csv"
importance_file = project_dir / "outputs" / "feature_importance.csv"

output_dir = project_dir / "outputs" / "charts"
output_dir.mkdir(parents=True, exist_ok=True)

for file in [
    data_file,
    metrics_file,
    predictions_file,
    importance_file,
]:
    if not file.exists():
        raise FileNotFoundError(f"Required file not found: {file}")

df = pd.read_csv(data_file)
metrics = pd.read_csv(metrics_file)
predictions = pd.read_csv(predictions_file)
importance = pd.read_csv(importance_file)

required_metrics = {
    "Model", "Accuracy", "Precision", "Recall",
    "F1 Score", "ROC-AUC", "MAE", "R2 Score"
}

required_predictions = {
    "Model", "Actual", "Predicted", "Default_Probability"
}

if not required_metrics.issubset(metrics.columns):
    raise ValueError("Metrics file is missing required columns.")

if not required_predictions.issubset(predictions.columns):
    raise ValueError("Predictions file is missing required columns.")

if not {"Feature", "Importance"}.issubset(importance.columns):
    raise ValueError("Feature importance file is missing required columns.")

if "default" not in df.columns:
    raise ValueError("Dataset does not contain the 'default' column.")

models = ["Logistic Regression", "Random Forest"]

for model_name in models:
    model_data = predictions[
        predictions["Model"] == model_name
    ]

    if len(model_data) == 0:
        raise ValueError(f"No predictions found for {model_name}.")

    if model_data["Actual"].isna().any():
        raise ValueError(f"Missing actual labels for {model_name}.")

    if model_data["Predicted"].isna().any():
        raise ValueError(f"Missing predictions for {model_name}.")


# --------------------------------------------------
# 2. Chart: loan default distribution
# --------------------------------------------------
counts = df["default"].dropna().value_counts().sort_index()

labels = {
    0: "No Default",
    1: "Default",
}

fig, ax = plt.subplots(figsize=(8, 5))

bars = ax.bar(
    [labels.get(int(value), str(value)) for value in counts.index],
    counts.values,
)

ax.set_title(
    "Loan Default Distribution",
    fontsize=15,
    fontweight="bold",
    pad=15,
)
ax.set_ylabel("Number of Records")
ax.set_xlabel("Loan Status")
ax.bar_label(bars, fmt="%d", padding=4)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(
    output_dir / "default_distribution.png",
    dpi=250,
    bbox_inches="tight",
)
plt.close(fig)


# --------------------------------------------------
# 3. Chart: classification model comparison
# --------------------------------------------------
classification_metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1 Score",
    "ROC-AUC",
]

comparison = metrics.set_index("Model")[
    classification_metrics
]

comparison = comparison.loc[models]

fig, ax = plt.subplots(figsize=(11, 6))

comparison.plot(
    kind="bar",
    ax=ax,
    width=0.75,
)

ax.set_title(
    "Classification Performance Comparison",
    fontsize=15,
    fontweight="bold",
    pad=15,
)
ax.set_ylabel("Score")
ax.set_xlabel("Machine Learning Model")
ax.set_ylim(0, 1.12)
ax.set_xticklabels(models, rotation=0)
ax.legend(
    title="Evaluation Metrics",
    loc="upper center",
    bbox_to_anchor=(0.5, -0.13),
    ncol=3,
)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(
    output_dir / "model_comparison.png",
    dpi=250,
    bbox_inches="tight",
)
plt.close(fig)


# --------------------------------------------------
# 4. Chart: confusion matrices for both models
# --------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

for ax, model_name in zip(axes, models):

    model_data = predictions[
        predictions["Model"] == model_name
    ]

    actual = model_data["Actual"].astype(int)
    predicted = model_data["Predicted"].astype(int)

    cm = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1],
    )

    display = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["No Default", "Default"],
    )

    display.plot(
        ax=ax,
        cmap="Blues",
        colorbar=False,
        values_format="d",
    )

    ax.set_title(
        model_name,
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("Actual Label")

fig.suptitle(
    "Confusion Matrix Comparison",
    fontsize=15,
    fontweight="bold",
)

fig.tight_layout()
fig.savefig(
    output_dir / "confusion_matrices.png",
    dpi=250,
    bbox_inches="tight",
)
plt.close(fig)


# --------------------------------------------------
# 5. Chart: ROC curves for both models
# --------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 7))

for model_name in models:

    model_data = predictions[
        predictions["Model"] == model_name
    ]

    actual = model_data["Actual"].astype(int)
    probabilities = model_data["Default_Probability"]

    if actual.nunique() != 2:
        raise ValueError(
            f"Both classes are required for ROC curve: {model_name}"
        )

    fpr, tpr, thresholds = roc_curve(
        actual,
        probabilities,
    )

    auc_value = metrics.loc[
        metrics["Model"] == model_name,
        "ROC-AUC",
    ].iloc[0]

    ax.plot(
        fpr,
        tpr,
        linewidth=2.5,
        label=f"{model_name} (AUC = {auc_value:.4f})",
    )

ax.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    linewidth=1.5,
    label="Random Classifier",
)

ax.set_title(
    "ROC Curve Comparison",
    fontsize=15,
    fontweight="bold",
    pad=15,
)
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.02)
ax.legend(loc="lower right")
ax.grid(alpha=0.25)

fig.tight_layout()
fig.savefig(
    output_dir / "roc_curve.png",
    dpi=250,
    bbox_inches="tight",
)
plt.close(fig)


# --------------------------------------------------
# 6. Additional chart: Random Forest feature importance
# --------------------------------------------------
top_features = importance.sort_values(
    by="Importance",
    ascending=False,
).head(10)

top_features = top_features.sort_values(
    by="Importance",
    ascending=True,
)

fig, ax = plt.subplots(figsize=(10, 7))

bars = ax.barh(
    top_features["Feature"],
    top_features["Importance"],
)

ax.set_title(
    "Top 10 Random Forest Feature Importances",
    fontsize=15,
    fontweight="bold",
    pad=15,
)
ax.set_xlabel("Feature Importance")
ax.set_ylabel("Processed Input Features")
ax.bar_label(bars, fmt="%.3f", padding=3)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", alpha=0.25)

fig.tight_layout()
fig.savefig(
    output_dir / "feature_importance.png",
    dpi=250,
    bbox_inches="tight",
)
plt.close(fig)


# --------------------------------------------------
# 7. Report generated charts
# --------------------------------------------------
chart_files = [
    "default_distribution.png",
    "model_comparison.png",
    "confusion_matrices.png",
    "roc_curve.png",
    "feature_importance.png",
]

print("\nCharts successfully generated:")
print("Chart directory:", output_dir)

for filename in chart_files:
    chart_path = output_dir / filename

    if not chart_path.exists():
        raise FileNotFoundError(
            f"Chart generation failed: {chart_path}"
        )

    print(" -", filename)

print("\nAll five visualisations generated successfully.")
