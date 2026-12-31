"""Tests for Departments, ProductionLines, Shifts, and Operators."""
import pytest


@pytest.mark.django_db
def test_create_production_line_and_operator(api_client, super_admin, factory_a):
    api_client.force_authenticate(user=super_admin)
    line_res = api_client.post(
        "/api/v1/factories/lines/",
        {
            "factory": str(factory_a.id),
            "code": "L-99",
            "name": "Line Ninety-Nine",
            "status": "active",
            "target_units_per_hour": 80,
        },
        format="json",
    )
    assert line_res.status_code == 201

    op_res = api_client.post(
        "/api/v1/factories/operators/",
        {
            "employee_code": "OP-9999",
            "full_name": "Jordan Blake",
            "factory": str(factory_a.id),
            "assigned_line": line_res.data["id"],
            "skill_level": "senior",
        },
        format="json",
    )
    assert op_res.status_code == 201
    assert op_res.data["employee_code"] == "OP-9999"
