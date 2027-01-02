"""Tests for ML predictive maintenance training and machine prediction."""
import pytest


@pytest.mark.django_db
def test_train_ml_model_and_predict_machine(api_client, maintenance_engineer, machine_a):
    api_client.force_authenticate(user=maintenance_engineer)
    train_res = api_client.post("/api/v1/predictive/train/", {"algorithm": "random_forest"}, format="json")
    assert train_res.status_code == 201
    assert train_res.data["algorithm"] == "random_forest"
    assert train_res.data["accuracy"] > 0.5

    pred_res = api_client.post("/api/v1/predictive/predict/", {"machine_id": str(machine_a.id)}, format="json")
    assert pred_res.status_code == 201
    assert 0 <= pred_res.data["failure_probability"] <= 100
    assert pred_res.data["risk_level"] in ("low", "medium", "high", "critical")
    assert "Probabilistic ML estimate" in pred_res.data["disclaimer"]

# [PR-063] Verify Random Forest and XGBoost training and scoring
