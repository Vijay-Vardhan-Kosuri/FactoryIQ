"""Tests for XGBoost predictive maintenance training and evaluation plots."""
import numpy as np
import pytest
from apps.predictive_analytics.evaluation import generate_evaluation_plots
from apps.predictive_analytics.ml_pipeline import PredictiveMaintenanceService


@pytest.mark.django_db
def test_xgboost_training_and_offline_evaluation_plots(tmp_path, machine_a):
    model_ver = PredictiveMaintenanceService.train_models(algorithm="xgboost")
    assert model_ver.is_active is True
    assert model_ver.roc_auc >= 0.5

    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_pred = np.array([0, 0, 1, 0, 0, 1])
    y_prob = np.array([0.1, 0.2, 0.9, 0.4, 0.15, 0.85])
    plots = generate_evaluation_plots(
        y_true, y_pred, y_prob, ["temp", "vib"], np.array([0.4, 0.6]), tmp_path
    )
    assert "confusion_matrix" in plots
    assert "roc_curve" in plots
    assert "feature_importance" in plots
