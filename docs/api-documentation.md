# API & WebSocket Documentation

Base URL: `/api/v1/`
Interactive OpenAPI / Swagger UI: `/api/docs/`

## Key Endpoints

### Authentication & Users
- `POST /api/v1/auth/register/` — Register a new user
- `POST /api/v1/auth/login/` — Obtain JWT access/refresh tokens + user profile
- `POST /api/v1/auth/logout/` — Blacklist refresh token
- `POST /api/v1/auth/token/refresh/` — Rotate access token
- `GET / PATCH /api/v1/auth/profile/` — View or update profile
- `POST /api/v1/auth/change-password/` — Change password
- `POST /api/v1/auth/password-reset/` & `/confirm/` — Password reset workflow
- `GET / POST /api/v1/auth/users/` — User management (Super Admin)

### RBAC & Audit
- `GET /api/v1/rbac/roles/` — List roles and permissions
- `GET / POST /api/v1/rbac/assignments/` — Assign roles with optional factory scope
- `GET /api/v1/rbac/audit-logs/` — Immutable security & operational audit logs

### Manufacturing Modules
- `GET / POST /api/v1/factories/` — Factories, `/lines/`, `/departments/`, `/shifts/`, `/operators/`
- `GET / POST /api/v1/machines/` — Machines, `/:id/oee/`, `/analytics/`, `/:id/update-status/`
- `GET / POST /api/v1/production/orders/`, `/targets/`, `/records/`, `/summary/`
- `GET / POST /api/v1/sensors/devices/`, `/readings/`, `/ingest/`, `/devices/simulate/`
- `GET / POST /api/v1/predictive/models/`, `/results/`, `/train/`, `/predict/`
- `GET / POST /api/v1/costs/records/`, `/energy/`, `/summary/`
- `GET / POST /api/v1/quality/products/`, `/inspections/`, `/defects/`, `/summary/`
- `GET / POST /api/v1/downtime/records/`, `/predictions/`, `/predict/`, `/summary/`
- `GET / POST /api/v1/maintenance/work-orders/`, `/requests/`, `/records/`, `/failures/`
- `GET /api/v1/reports/dashboard/`, `/preview/`, `/export/?type=...&export_format=csv|xlsx|pdf`

## WebSocket Channels
- `ws://localhost:8000/ws/production/` — Real-time production output and order status events
- `ws://localhost:8000/ws/sensors/` — Real-time IoT sensor readings and anomaly flags
- `ws://localhost:8000/ws/notifications/` — Real-time critical alerts
