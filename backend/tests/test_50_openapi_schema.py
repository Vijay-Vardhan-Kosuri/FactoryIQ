"""Tests for OpenAPI schema endpoint."""
import pytest


@pytest.mark.django_db
def test_openapi_schema_accessible(api_client):
    schema_res = api_client.get("/api/schema/")
    assert schema_res.status_code == 200
    assert "/api/v1/auth/login/" in str(schema_res.content)
