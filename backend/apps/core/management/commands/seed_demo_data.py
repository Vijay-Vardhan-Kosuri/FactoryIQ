"""Management command to seed realistic industrial demo data."""

import random
from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.authorization.models import Role, SystemConfiguration, UserRoleAssignment
from apps.authorization.services import AuditService, RBACService
from apps.cost_analysis.models import EnergyConsumption, ProductionCost
from apps.downtime.models import DowntimeRecord
from apps.downtime.views import DowntimeMLService
from apps.factories.models import Department, Factory, Operator, ProductionLine, Shift
from apps.machines.models import Machine
from apps.maintenance.models import (
    FailureRecord,
    MaintenanceRecord,
    MaintenanceRequest,
    MaintenanceWorkOrder,
)
from apps.predictive_analytics.ml_pipeline import PredictiveMaintenanceService
from apps.production.models import ProductionOrder, ProductionRecord, ProductionTarget
from apps.quality.models import DefectRecord, Product, ProductInspection
from apps.sensors.models import MachineSensor, SensorReading

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds realistic manufacturing platform demo data across all modules."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding RBAC roles and permissions...")
        RBACService.seed_default_roles_and_permissions()

        self.stdout.write("Seeding factories, departments, lines, shifts...")
        factories_data = [
            (
                "FAC-DET-01",
                "Detroit Automotive Assembly",
                "Detroit, MI",
                "United States",
                "Automotive",
                2400,
            ),
            (
                "FAC-AUS-02",
                "Austin Precision Electronics",
                "Austin, TX",
                "United States",
                "Industrial Electronics",
                1800,
            ),
            (
                "FAC-MUC-03",
                "Munich Powertrain Plant",
                "Munich, BY",
                "Germany",
                "Powertrain & Robotics",
                2100,
            ),
        ]
        factories = []
        for code, name, loc, country, ind, cap in factories_data:
            f, _ = Factory.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "location": loc,
                    "country": country,
                    "industry_type": ind,
                    "capacity_units_per_day": cap,
                },
            )
            factories.append(f)

        self.stdout.write("Seeding demo users and role assignments...")
        demo_users = [
            (
                "admin@factoryiq.io",
                "superadmin",
                "Elena",
                "Vance",
                Role.SUPER_ADMIN,
                None,
                "VP of Manufacturing Operations",
            ),
            (
                "factory.mgr@factoryiq.io",
                "factory_mgr",
                "Marcus",
                "Chen",
                Role.FACTORY_MANAGER,
                factories[0],
                "Plant Director",
            ),
            (
                "prod.mgr@factoryiq.io",
                "prod_mgr",
                "Sarah",
                "Jenkins",
                Role.PRODUCTION_MANAGER,
                factories[0],
                "Production Manager",
            ),
            (
                "maint.eng@factoryiq.io",
                "maint_eng",
                "David",
                "Kowalski",
                Role.MAINTENANCE_ENGINEER,
                factories[0],
                "Lead Reliability Engineer",
            ),
            (
                "quality.insp@factoryiq.io",
                "quality_insp",
                "Priya",
                "Nair",
                Role.QUALITY_INSPECTOR,
                factories[0],
                "Senior QA Inspector",
            ),
            (
                "operator@factoryiq.io",
                "operator1",
                "Carlos",
                "Mendez",
                Role.MACHINE_OPERATOR,
                factories[0],
                "CNC Line Operator",
            ),
            (
                "analyst@factoryiq.io",
                "data_analyst",
                "Hannah",
                "Lindqvist",
                Role.DATA_ANALYST,
                None,
                "Industrial Data Scientist",
            ),
        ]
        users_map = {}
        for email, uname, fn, ln, role_code, scoped_factory, title in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": uname,
                    "first_name": fn,
                    "last_name": ln,
                    "job_title": title,
                    "is_staff": role_code == Role.SUPER_ADMIN,
                    "is_superuser": role_code == Role.SUPER_ADMIN,
                    "is_active": True,
                },
            )
            if created:
                user.set_password("Demo@2026!")
                user.save()
            role = Role.objects.get(code=role_code)
            UserRoleAssignment.objects.get_or_create(
                user=user,
                role=role,
                factory=scoped_factory,
                department=None,
                defaults={"is_active": True},
            )
            users_map[role_code] = user

        factories[0].manager = users_map[Role.FACTORY_MANAGER]
        factories[0].save(update_fields=["manager"])

        departments = []
        lines = []
        shifts = []
        for idx, fac in enumerate(factories):
            for d_code, d_name in [("BODY", "Body & Stamping"), ("ASSY", "Final Assembly")]:
                dept, _ = Department.objects.get_or_create(
                    factory=fac, code=d_code, defaults={"name": d_name}
                )
                departments.append(dept)

            for l_idx, (l_code, l_name, cap_hr) in enumerate(
                [
                    (f"L{idx+1}-A", f"{fac.code} Line Alpha", 75),
                    (f"L{idx+1}-B", f"{fac.code} Line Beta", 60),
                    (f"L{idx+1}-C", f"{fac.code} Line Gamma", 50),
                ]
            ):
                line, _ = ProductionLine.objects.get_or_create(
                    factory=fac,
                    code=l_code,
                    defaults={
                        "department": departments[-1],
                        "name": l_name,
                        "status": "active" if l_idx < 2 else "maintenance",
                        "target_units_per_hour": cap_hr,
                    },
                )
                lines.append(line)

            for s_code, s_name, st, et in [
                ("SHIFT-1", "Morning Shift", time(6, 0), time(14, 0)),
                ("SHIFT-2", "Afternoon Shift", time(14, 0), time(22, 0)),
                ("SHIFT-3", "Night Shift", time(22, 0), time(6, 0)),
            ]:
                sh, _ = Shift.objects.get_or_create(
                    factory=fac,
                    code=s_code,
                    defaults={"name": s_name, "start_time": st, "end_time": et},
                )
                shifts.append(sh)

        operators = []
        for i in range(1, 10):
            fac = factories[(i - 1) % len(factories)]
            line = [ln for ln in lines if ln.factory_id == fac.id][0]
            sh = [s for s in shifts if s.factory_id == fac.id][0]
            op, _ = Operator.objects.get_or_create(
                employee_code=f"OP-{1000 + i}",
                defaults={
                    "full_name": f"Operator {i:02d}",
                    "factory": fac,
                    "assigned_line": line,
                    "shift": sh,
                    "skill_level": ["junior", "mid", "senior", "lead"][i % 4],
                    "user": users_map[Role.MACHINE_OPERATOR] if i == 1 else None,
                },
            )
            operators.append(op)

        self.stdout.write("Seeding industrial machines and sensors...")
        rng = random.Random(42)
        machines = []
        categories = [
            "cnc_mill",
            "robotic_arm",
            "stamping_press",
            "injection_molder",
            "assembly_station",
        ]
        manufacturers = ["Fanuc", "Siemens", "ABB Robotics", "Haas Automation", "KUKA"]
        statuses = ["running", "running", "running", "idle", "under_maintenance"]
        for i in range(1, 16):
            fac = factories[(i - 1) % len(factories)]
            fac_lines = [ln for ln in lines if ln.factory_id == fac.id]
            line = fac_lines[(i - 1) % len(fac_lines)]
            st = statuses[i % len(statuses)]
            temp = round(rng.uniform(42.0, 84.0), 1)
            vib = round(rng.uniform(0.8, 4.6), 2)
            m, _ = Machine.objects.get_or_create(
                machine_code=f"MCH-{100 + i}",
                defaults={
                    "name": f"{manufacturers[i % len(manufacturers)]} Unit {i:02d}",
                    "category": categories[i % len(categories)],
                    "manufacturer": manufacturers[i % len(manufacturers)],
                    "model_number": f"IND-{2000 + i * 15}",
                    "serial_number": f"SN-{90000 + i * 111}",
                    "installation_date": timezone.now().date() - timedelta(days=365 * (1 + i % 4)),
                    "factory": fac,
                    "production_line": line,
                    "status": st,
                    "operating_hours": round(rng.uniform(800, 9500), 1),
                    "rated_capacity_per_hour": 60 + (i % 4) * 15,
                    "temperature": temp,
                    "vibration": vib,
                    "pressure": round(rng.uniform(5.5, 8.2), 2),
                    "energy_consumption_kwh": round(rng.uniform(400, 4200), 1),
                    "last_maintenance_date": timezone.now().date()
                    - timedelta(days=rng.randint(5, 60)),
                },
            )
            machines.append(m)

            for s_type, unit, mn, mx in [
                ("temperature", "°C", 25.0, 78.0),
                ("vibration", "mm/s", 0.2, 3.8),
            ]:
                sensor, _ = MachineSensor.objects.get_or_create(
                    sensor_code=f"SNS-{m.machine_code}-{s_type[:3].upper()}",
                    defaults={
                        "name": f"{m.machine_code} {s_type.title()} Sensor",
                        "sensor_type": s_type,
                        "machine": m,
                        "factory": fac,
                        "unit": unit,
                        "min_threshold": mn,
                        "max_threshold": mx,
                        "mqtt_topic": f"factory/sensors/{m.machine_code}/{s_type}",
                        "last_reading_at": timezone.now(),
                        "is_simulated": True,
                    },
                )
                if sensor.readings.count() == 0:
                    for h in range(5):
                        val = round(rng.uniform(mn + 5, mx + 2), 2)
                        SensorReading.objects.create(
                            sensor=sensor,
                            machine=m,
                            value=val,
                            unit=unit,
                            is_anomaly=val > mx or val < mn,
                            is_simulated=True,
                            source="simulator",
                            recorded_at=timezone.now() - timedelta(hours=h * 2),
                        )

        self.stdout.write("Seeding production orders, targets, and records...")
        today = timezone.now().date()
        for line in lines:
            ProductionTarget.objects.get_or_create(
                production_line=line,
                target_date=today,
                shift=None,
                defaults={"factory": line.factory, "target_units": line.target_units_per_hour * 8},
            )

        orders = []
        for i in range(1, 13):
            line = lines[(i - 1) % len(lines)]
            target_qty = rng.randint(400, 1200)
            prod_qty = int(target_qty * rng.uniform(0.45, 1.0))
            st = (
                "completed"
                if prod_qty >= target_qty
                else ("delayed" if i % 5 == 0 else "in_progress")
            )
            order, created = ProductionOrder.objects.get_or_create(
                order_number=f"PO-2026-{1000 + i}",
                defaults={
                    "product_name": f"Precision Housing Assembly MK-{i}",
                    "product_sku": f"SKU-PH-{200 + i}",
                    "factory": line.factory,
                    "production_line": line,
                    "target_quantity": target_qty,
                    "produced_quantity": prod_qty,
                    "wip_inventory": rng.randint(20, 140),
                    "status": st,
                    "priority": ["medium", "high", "urgent"][i % 3],
                    "scheduled_start": timezone.now() - timedelta(days=2),
                    "scheduled_end": timezone.now() + timedelta(days=2),
                    "is_bottleneck": i % 4 == 0,
                    "created_by": users_map[Role.PRODUCTION_MANAGER],
                },
            )
            orders.append(order)
            if created:
                for h in range(3):
                    ProductionRecord.objects.create(
                        production_order=order,
                        factory=line.factory,
                        production_line=line,
                        quantity_produced=max(prod_qty // 3, 25),
                        quantity_defective=rng.randint(0, 4),
                        wip_units=rng.randint(15, 60),
                        recorded_at=timezone.now() - timedelta(hours=h * 3),
                        is_simulated=True,
                    )

        self.stdout.write("Seeding quality products, inspections, and defects...")
        products = []
        for i in range(1, 7):
            p, _ = Product.objects.get_or_create(
                sku=f"SKU-PH-{200 + i}",
                defaults={
                    "name": f"Precision Housing MK-{i}",
                    "category": "Powertrain",
                    "unit_price": 145.0 + i * 20,
                },
            )
            products.append(p)

        for i in range(1, 11):
            fac = factories[(i - 1) % len(factories)]
            prod = products[(i - 1) % len(products)]
            inspected = 200
            rejected = rng.randint(2, 14)
            accepted = inspected - rejected
            insp, created = ProductInspection.objects.get_or_create(
                inspection_code=f"INSP-2026-{500 + i}",
                defaults={
                    "product": prod,
                    "factory": fac,
                    "inspector": users_map[Role.QUALITY_INSPECTOR],
                    "inspected_units": inspected,
                    "accepted_units": accepted,
                    "rejected_units": rejected,
                    "rework_units": rng.randint(1, 5),
                    "approval_status": "approved" if rejected < 10 else "pending",
                },
            )
            if created:
                DefectRecord.objects.create(
                    inspection=insp,
                    factory=fac,
                    product=prod,
                    category=[
                        "dimensional",
                        "surface",
                        "material",
                        "assembly",
                        "electrical",
                        "functional",
                    ][i % 6],
                    severity=["minor", "major", "critical"][i % 3],
                    quantity=rejected,
                    description=f"Automated inspection variance detected on batch {insp.inspection_code}",
                    root_cause="Tooling calibration drift",
                    corrective_action="Recalibrated CNC offset",
                )

        self.stdout.write("Seeding production costs, energy, downtime, and maintenance...")
        for i in range(1, 10):
            fac = factories[(i - 1) % len(factories)]
            p_date = today - timedelta(days=i * 2)
            if not ProductionCost.objects.filter(factory=fac, period_date=p_date).exists():
                ProductionCost.objects.create(
                    factory=fac,
                    period_date=p_date,
                    raw_material_cost=round(rng.uniform(12000, 22000), 2),
                    labor_cost=round(rng.uniform(6000, 11000), 2),
                    electricity_cost=round(rng.uniform(2200, 4800), 2),
                    machine_operating_cost=round(rng.uniform(3500, 6500), 2),
                    maintenance_cost=round(rng.uniform(1200, 3800), 2),
                    overhead_cost=round(rng.uniform(2000, 4000), 2),
                    estimated_total_cost=round(rng.uniform(28000, 48000), 2),
                    units_produced=rng.randint(600, 1400),
                )

        for m in machines[:10]:
            if not EnergyConsumption.objects.filter(machine=m, recorded_date=today).exists():
                EnergyConsumption.objects.create(
                    factory=m.factory,
                    machine=m,
                    recorded_date=today,
                    kwh_consumed=round(rng.uniform(180, 520), 2),
                    peak_demand_kw=round(rng.uniform(35, 95), 2),
                    cost_per_kwh=0.14,
                )

        for i, m in enumerate(machines[:8], start=1):
            if not DowntimeRecord.objects.filter(machine=m).exists():
                st_t = timezone.now() - timedelta(hours=4 + i)
                DowntimeRecord.objects.create(
                    factory=m.factory,
                    production_line=m.production_line,
                    machine=m,
                    downtime_type=["unplanned", "planned", "maintenance", "breakdown"][i % 4],
                    root_cause_category=["mechanical", "electrical", "thermal", "scheduled_pm"][
                        i % 4
                    ],
                    start_time=st_t,
                    end_time=st_t + timedelta(minutes=rng.randint(25, 180)),
                    estimated_cost=round(rng.uniform(450, 3200), 2),
                    root_cause_notes="Sensor threshold exceedance triggered inspection stop.",
                    reported_by=users_map[Role.MAINTENANCE_ENGINEER],
                )

            MaintenanceRequest.objects.get_or_create(
                request_code=f"MR-2026-{300 + i}",
                defaults={
                    "factory": m.factory,
                    "machine": m,
                    "requested_by": users_map[Role.MACHINE_OPERATOR],
                    "title": f"Inspect vibration & spindle bearing on {m.machine_code}",
                    "description": "Elevated vibration reading observed during morning shift.",
                    "priority": "high" if i % 2 == 0 else "medium",
                },
            )
            wo, _ = MaintenanceWorkOrder.objects.get_or_create(
                work_order_number=f"WO-2026-{700 + i}",
                defaults={
                    "factory": m.factory,
                    "machine": m,
                    "assigned_to": users_map[Role.MAINTENANCE_ENGINEER],
                    "title": f"Preventive Calibration - {m.machine_code}",
                    "description": "Check alignment, lubrication, and thermal sensors.",
                    "maintenance_type": ["preventive", "corrective", "predictive"][i % 3],
                    "priority": ["medium", "high", "critical"][i % 3],
                    "status": ["open", "assigned", "in_progress", "completed"][i % 4],
                    "estimated_cost": 850.00,
                    "actual_cost": 790.00 if i % 4 == 3 else 0.00,
                    "spare_parts_used": ["Bearing Kit SKF-6205", "Thermal Paste"],
                },
            )
            if i <= 5 and not FailureRecord.objects.filter(machine=m).exists():
                FailureRecord.objects.create(
                    machine=m,
                    factory=m.factory,
                    failure_code=f"FAIL-{400 + i}",
                    severity="major",
                    component="Spindle Servo Drive",
                    root_cause="Overheating due to clogged cooling filter",
                    repair_cost=1450.00,
                )
            if i <= 5 and not MaintenanceRecord.objects.filter(machine=m).exists():
                MaintenanceRecord.objects.create(
                    work_order=wo,
                    machine=m,
                    factory=m.factory,
                    technician=users_map[Role.MAINTENANCE_ENGINEER],
                    maintenance_type="preventive",
                    duration_hours=2.5,
                    cost=790.00,
                    summary="Replaced filter and recalibrated spindle.",
                )

        self.stdout.write(
            "Training XGBoost predictive maintenance model & running initial predictions..."
        )
        PredictiveMaintenanceService.train_models(
            algorithm="xgboost", trained_by=users_map[Role.DATA_ANALYST]
        )
        for m in machines:
            if not m.predictions.exists():
                PredictiveMaintenanceService.predict_machine(m)
            if not m.downtime_predictions.exists():
                DowntimeMLService.predict_for_machine(m)

        SystemConfiguration.objects.get_or_create(
            key="iot_simulator_enabled",
            defaults={
                "value": {"enabled": True, "interval_seconds": 30},
                "description": "Simulated IoT telemetry stream",
            },
        )
        AuditService.log(
            actor=users_map[Role.SUPER_ADMIN],
            action="demo_data_seeded",
            module="core",
            details={"factories": len(factories), "machines": len(machines)},
        )
        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
