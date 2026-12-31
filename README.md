# FactoryIQ — Manufacturing & Industrial Analytics Platform

FactoryIQ is a full-stack enterprise Manufacturing & Industrial Analytics Platform built with **Django REST Framework**, **Django Channels**, **PostgreSQL**, **Celery/Redis**, **Scikit-learn & XGBoost**, **Paho MQTT**, and **React + TypeScript + Tailwind CSS + Recharts**.

## Business Problem
Modern multi-plant manufacturing organizations face fragmented visibility across production lines, equipment health, unplanned downtime, quality defects, and unit production costs. FactoryIQ unifies real-time shop-floor telemetry, role-based operational workflows, predictive maintenance ML models, and executive BI reporting into one secure platform.

## Key Features
- **Authentication & RBAC (7 Enterprise Roles)**: Super Admin, Factory Manager, Production Manager, Maintenance Engineer, Quality Inspector, Machine Operator, and Data Analyst with factory-level data isolation, lockout protection, and immutable audit logs.
- **Executive Operations Dashboard**: Centralized KPIs (OEE, Utilization, Output Today, Target Achievement, Defect Rate, Downtime, Production & Maintenance Costs) with period, factory, and line filters.
- **Real-Time Production Monitoring**: Production orders, targets, shift/hourly output, WIP inventory, bottleneck tracking, and live WebSocket updates.
- **Machine Performance Analytics**: Live OEE (`Availability × Performance × Quality`), operating hours, energy consumption, and fleet comparison.
- **Predictive Maintenance (ML)**: XGBoost & Random Forest models for failure probability classification, risk levels, and Remaining Useful Life (RUL) estimation with explicit probabilistic disclaimers.
- **IoT & MQTT Integration**: Sensor registration, threshold alerting, REST/MQTT ingestion, and built-in industrial telemetry simulator.
- **Cost, Quality, Downtime & Maintenance**: Unit cost variance, energy tracking, inspection approvals, defect categorization, downtime ML risk prediction, and work order lifecycle management.
- **BI Reporting**: Live preview and downloadable **CSV**, **Excel (.xlsx)**, and **PDF** exports.

## Documentation
- [Architecture Overview](docs/architecture.md)
- [Database ER Diagram](docs/database-er-diagram.md)
- [API & WebSocket Documentation](docs/api-documentation.md)

## Quick Start on Localhost (Without Docker)

### 1. Backend Setup
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data
.\.venv\Scripts\daphne.exe -b 0.0.0.0 -p 8000 config.asgi:application
```

### 2. Frontend Setup
```powershell
cd frontend
npm.cmd run dev
```
Open **http://localhost:5173** in your browser.

## Docker Compose Setup (PostgreSQL + Redis + Mosquitto + Celery)
```bash
docker compose up --build
```

## Demo Credentials
All demo accounts use password **`Demo@2026!`**:
| Role | Email |
| :--- | :--- |
| Super Admin | `admin@factoryiq.io` |
| Factory Manager | `factory.mgr@factoryiq.io` |
| Production Manager | `prod.mgr@factoryiq.io` |
| Maintenance Engineer | `maint.eng@factoryiq.io` |
| Quality Inspector | `quality.insp@factoryiq.io` |
| Machine Operator | `operator@factoryiq.io` |
| Data Analyst | `analyst@factoryiq.io` |

## Testing & CI/CD
- **Backend Tests**: `cd backend && .\.venv\Scripts\pytest.exe --cov=apps`
- **Frontend Tests**: `cd frontend && npm.cmd run test:coverage`
- **E2E Tests**: `cd frontend && npm.cmd run test:e2e`
- **CI Pipeline**: `.github/workflows/ci.yml` runs linting, formatting, Django checks, migration checks, PostgreSQL/Redis integration tests, coverage, Bandit security scan, TypeScript check, Vitest, and production build.

<!-- [PR-001] Document repository layout and module boundaries -->
