# Architecture Overview

## System Architecture

FactoryIQ follows a modular, service-oriented full-stack architecture:

```mermaid
flowchart LR
    UI["React + TypeScript + Vite SPA"] -->|HTTPS / REST JSON| API["Django REST Framework (/api/v1)"]
    UI -->|WebSocket (WSS)| ASGI["Daphne ASGI + Django Channels"]
    IOT["Industrial IoT / MQTT / Simulator"] -->|MQTT / REST| API
    API --> SVC["Service Layer (RBAC, OEE, Cost, Quality, Reporting)"]
    SVC --> ORM["Django ORM"]
    ORM --> PG["PostgreSQL 16"]
    SVC --> ML["ML Pipeline (Scikit-learn, XGBoost, Joblib)"]
    ASGI --> REDIS["Redis 7 Channel Layer & Broker"]
    CELERY["Celery Workers"] --> REDIS
    CELERY --> SVC
```

## Backend Modular Applications (`backend/apps/`)

1. `core` — Timestamped & soft-delete base models, centralized exception handler, request logging middleware, pagination, health check, and `seed_demo_data` management command.
2. `accounts` — Custom `User` model, JWT authentication, account lockout after 5 failed logins, `LoginHistory`, `UserActivity`, `PasswordResetToken`, and user management.
3. `authorization` — `Role`, `Permission`, `UserRoleAssignment`, factory-level & department-level data isolation (`FactoryScopeMixin`), `AuditLog`, and `SystemConfiguration`.
4. `factories` — `Factory`, `Department`, `ProductionLine`, `Shift`, and `Operator`.
5. `machines` — `Machine` asset registry and `MachineAnalyticsService` for live OEE (`Availability × Performance × Quality`) and utilization.
6. `production` — `ProductionOrder`, `ProductionTarget`, `ProductionRecord`, and `ProductionConsumer` WebSocket (`ws/production/`).
7. `sensors` — `MachineSensor`, `SensorReading`, Paho MQTT client, REST ingestion validation, threshold alerting, and IoT simulator (`ws/sensors/`).
8. `predictive_analytics` — `MLModelVersion`, `PredictiveMaintenanceResult`, XGBoost/RandomForest failure classification and RUL regression.
9. `cost_analysis` — `ProductionCost`, `EnergyConsumption`, and variance analytics.
10. `quality` — `Product`, `ProductInspection`, `DefectRecord`, `QualityReport`, and approval workflows.
11. `downtime` — `DowntimeRecord`, `DowntimePrediction`, and ML downtime risk estimation.
12. `maintenance` — `MaintenanceRequest`, `MaintenanceWorkOrder`, `MaintenanceRecord`, and `FailureRecord`.
13. `reporting` — `ExecutiveDashboardService` and `ReportExportService` (CSV, Excel `.xlsx`, PDF).
14. `notifications` — `Notification` and `NotificationConsumer` (`ws/notifications/`).
