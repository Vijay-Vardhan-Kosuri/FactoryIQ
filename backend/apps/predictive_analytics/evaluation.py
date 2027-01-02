"""Offline ML model evaluation and diagnostic visualization using Matplotlib and Seaborn."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import auc, confusion_matrix, roc_curve


def generate_evaluation_plots(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: np.ndarray,
    feature_names: list[str],
    feature_importances: np.ndarray | None,
    output_dir: str | Path,
    prefix: str = "pm_eval",
) -> dict[str, str]:
    """Generate confusion matrix, ROC curve, and feature importance PNGs for offline review."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    artifacts = {}

    # 1. Confusion Matrix
    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        ax=ax,
        xticklabels=["Healthy", "Failure"],
        yticklabels=["Healthy", "Failure"],
    )
    ax.set_title("Equipment Failure Confusion Matrix")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    cm_path = out_path / f"{prefix}_confusion_matrix.png"
    fig.tight_layout()
    fig.savefig(cm_path, dpi=120)
    plt.close(fig)
    artifacts["confusion_matrix"] = str(cm_path)

    # 2. ROC Curve
    if len(np.unique(y_true)) > 1:
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        roc_auc = auc(fpr, tpr)
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.plot(fpr, tpr, color="#2563eb", lw=2, label=f"ROC (AUC = {roc_auc:.3f})")
        ax.plot([0, 1], [0, 1], color="#94a3b8", lw=1, linestyle="--")
        ax.set_title("Predictive Maintenance ROC Curve")
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate")
        ax.legend(loc="lower right")
        roc_path = out_path / f"{prefix}_roc_curve.png"
        fig.tight_layout()
        fig.savefig(roc_path, dpi=120)
        plt.close(fig)
        artifacts["roc_curve"] = str(roc_path)

    # 3. Feature Importances
    if feature_importances is not None and len(feature_importances) == len(feature_names):
        fig, ax = plt.subplots(figsize=(6, 4))
        order = np.argsort(feature_importances)
        ax.barh([feature_names[i] for i in order], feature_importances[order], color="#0f766e")
        ax.set_title("Sensor Feature Importance")
        ax.set_xlabel("Relative Importance")
        fi_path = out_path / f"{prefix}_feature_importance.png"
        fig.tight_layout()
        fig.savefig(fi_path, dpi=120)
        plt.close(fig)
        artifacts["feature_importance"] = str(fi_path)

    return artifacts

# [PR-064] Generate confusion matrix, ROC curve, and feature importance plots
