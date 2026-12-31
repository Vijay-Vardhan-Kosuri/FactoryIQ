"""Shared pytest fixtures for Manufacturing & Industrial Analytics Platform."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from apps.authorization.models import Role, UserRoleAssignment
from apps.authorization.services import RBACService
from apps.factories.models import Department, Factory, ProductionLine, Shift
from apps.machines.models import Machine
from apps.sensors.models import MachineSensor

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def seeded_rbac(db):
    RBACService.seed_default_roles_and_permissions()
    return Role.objects.all()


@pytest.fixture
def factory_a(db):
    return Factory.objects.create(
        code="FAC-TEST-A",
        name="Test Plant Alpha",
        location="Detroit, MI",
        country="United States",
        industry_type="Automotive",
        capacity_units_per_day=1200,
    )


@pytest.fixture
def factory_b(db):
    return Factory.objects.create(
        code="FAC-TEST-B",
        name="Test Plant Beta",
        location="Austin, TX",
        country="United States",
        industry_type="Electronics",
        capacity_units_per_day=900,
    )


@pytest.fixture
def line_a(db, factory_a):
    dept = Department.objects.create(factory=factory_a, code="ASSY", name="Assembly")
    return ProductionLine.objects.create(
        factory=factory_a,
        department=dept,
        code="LINE-A1",
        name="Alpha Line 1",
        status="active",
        target_units_per_hour=60,
    )


@pytest.fixture
def shift_a(db, factory_a):
    from datetime import time
    return Shift.objects.create(
        factory=factory_a,
        code="S1",
        name="Day Shift",
        start_time=time(6, 0),
        end_time=time(14, 0),
    )


@pytest.fixture
def machine_a(db, factory_a, line_a):
    from datetime import date
    return Machine.objects.create(
        machine_code="MCH-T01",
        name="Test CNC Mill 01",
        category="cnc_mill",
        manufacturer="Haas",
        installation_date=date(2024, 1, 10),
        factory=factory_a,
        production_line=line_a,
        status="running",
        operating_hours=1500.0,
        rated_capacity_per_hour=60,
        temperature=52.0,
        vibration=1.4,
        pressure=6.5,
    )


@pytest.fixture
def sensor_temp(db, factory_a, machine_a):
    return MachineSensor.objects.create(
        sensor_code="SNS-T01-TEMP",
        name="Test Temp Sensor",
        sensor_type="temperature",
        machine=machine_a,
        factory=factory_a,
        unit="°C",
        min_threshold=20.0,
        max_threshold=80.0,
    )


def _make_user_with_role(email: str, username: str, role_code: str, factory=None, is_superuser=False):
    user = User.objects.create_user(
        email=email,
        username=username,
        password="TestPass123!",
        first_name=role_code.split("_")[0].title(),
        last_name="Tester",
        is_superuser=is_superuser,
        is_staff=is_superuser,
    )
    role = Role.objects.get(code=role_code)
    UserRoleAssignment.objects.create(user=user, role=role, factory=factory, is_active=True)
    return user


@pytest.fixture
def super_admin(seeded_rbac):
    return _make_user_with_role("super@test.io", "super_tester", Role.SUPER_ADMIN, is_superuser=True)


@pytest.fixture
def factory_manager(seeded_rbac, factory_a):
    return _make_user_with_role("fm@test.io", "fm_tester", Role.FACTORY_MANAGER, factory=factory_a)


@pytest.fixture
def production_manager(seeded_rbac, factory_a):
    return _make_user_with_role("pm@test.io", "pm_tester", Role.PRODUCTION_MANAGER, factory=factory_a)


@pytest.fixture
def maintenance_engineer(seeded_rbac, factory_a):
    return _make_user_with_role("me@test.io", "me_tester", Role.MAINTENANCE_ENGINEER, factory=factory_a)


@pytest.fixture
def quality_inspector(seeded_rbac, factory_a):
    return _make_user_with_role("qi@test.io", "qi_tester", Role.QUALITY_INSPECTOR, factory=factory_a)


@pytest.fixture
def machine_operator(seeded_rbac, factory_a):
    return _make_user_with_role("op@test.io", "op_tester", Role.MACHINE_OPERATOR, factory=factory_a)


@pytest.fixture
def data_analyst(seeded_rbac):
    return _make_user_with_role("da@test.io", "da_tester", Role.DATA_ANALYST, factory=None)
