import { apiClient } from "./client";
import type {
  AuditLog,
  DefectRecord,
  DowntimePrediction,
  DowntimeRecord,
  ExecutiveDashboardData,
  Factory,
  Machine,
  MachineOEE,
  MachineSensor,
  MaintenanceRequest,
  MaintenanceWorkOrder,
  MLModelVersion,
  NotificationItem,
  Operator,
  PaginatedResponse,
  Permission,
  PredictiveMaintenanceResult,
  ProductInspection,
  ProductionCost,
  ProductionLine,
  ProductionOrder,
  ProductionRecord,
  Role,
  SensorReading,
  Shift,
  SystemConfiguration,
  User,
  UserRoleAssignment,
} from "../types";

export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post<{ access: string; refresh: string; user: User }>("/auth/login/", { email, password }),
  register: (payload: Record<string, string>) => apiClient.post<User>("/auth/register/", payload),
  logout: (refresh: string | null) => apiClient.post("/auth/logout/", { refresh }),
  profile: () => apiClient.get<User>("/auth/profile/"),
  updateProfile: (payload: Partial<User>) => apiClient.patch<User>("/auth/profile/", payload),
  changePassword: (old_password: string, new_password: string) =>
    apiClient.post("/auth/change-password/", { old_password, new_password }),
  requestPasswordReset: (email: string) => apiClient.post("/auth/password-reset/", { email }),
  confirmPasswordReset: (token: string, new_password: string) =>
    apiClient.post("/auth/password-reset/confirm/", { token, new_password }),
  listUsers: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<User>>("/auth/users/", { params }),
  createUser: (payload: Record<string, unknown>) => apiClient.post<User>("/auth/users/", payload),
  toggleUserActive: (id: string) => apiClient.post<User>(`/auth/users/${id}/toggle_active/`),
  loginHistory: () => apiClient.get("/auth/users/login-history/"),
};

export const rbacApi = {
  listRoles: () => apiClient.get<PaginatedResponse<Role>>("/rbac/roles/"),
  updateRolePermissions: (roleId: string, permission_codes: string[]) =>
    apiClient.patch<Role>(`/rbac/roles/${roleId}/`, { permission_codes }),
  listPermissions: () => apiClient.get<PaginatedResponse<Permission>>("/rbac/permissions/"),
  listAssignments: () => apiClient.get<PaginatedResponse<UserRoleAssignment>>("/rbac/assignments/"),
  assignRole: (payload: { user: string; role: string; factory?: string | null }) =>
    apiClient.post<UserRoleAssignment>("/rbac/assignments/", payload),
  revokeAssignment: (id: string) => apiClient.post(`/rbac/assignments/${id}/revoke/`),
  listAuditLogs: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<AuditLog>>("/rbac/audit-logs/", { params }),
  listSettings: () => apiClient.get<PaginatedResponse<SystemConfiguration>>("/rbac/settings/"),
  updateSetting: (id: string, value: Record<string, unknown>) =>
    apiClient.patch<SystemConfiguration>(`/rbac/settings/${id}/`, { value }),
};

export const factoriesApi = {
  list: (params?: Record<string, unknown>) => apiClient.get<PaginatedResponse<Factory>>("/factories/", { params }),
  create: (payload: Record<string, unknown>) => apiClient.post<Factory>("/factories/", payload),
  update: (id: string, payload: Record<string, unknown>) => apiClient.patch<Factory>(`/factories/${id}/`, payload),
  delete: (id: string) => apiClient.delete(`/factories/${id}/`),
  listLines: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<ProductionLine>>("/factories/lines/", { params }),
  createLine: (payload: Record<string, unknown>) => apiClient.post<ProductionLine>("/factories/lines/", payload),
  listShifts: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<Shift>>("/factories/shifts/", { params }),
  listOperators: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<Operator>>("/factories/operators/", { params }),
  createOperator: (payload: Record<string, unknown>) => apiClient.post<Operator>("/factories/operators/", payload),
};

export const machinesApi = {
  list: (params?: Record<string, unknown>) => apiClient.get<PaginatedResponse<Machine>>("/machines/", { params }),
  get: (id: string) => apiClient.get<Machine>(`/machines/${id}/`),
  create: (payload: Record<string, unknown>) => apiClient.post<Machine>("/machines/", payload),
  updateStatus: (id: string, status: string) => apiClient.post<Machine>(`/machines/${id}/update-status/`, { status }),
  oee: (id: string, days = 30) => apiClient.get<MachineOEE>(`/machines/${id}/oee/`, { params: { days } }),
  analytics: (params?: Record<string, unknown>) => apiClient.get<MachineOEE[]>("/machines/analytics/", { params }),
};

export const productionApi = {
  summary: (params?: Record<string, unknown>) => apiClient.get("/production/summary/", { params }),
  listOrders: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<ProductionOrder>>("/production/orders/", { params }),
  createOrder: (payload: Record<string, unknown>) => apiClient.post<ProductionOrder>("/production/orders/", payload),
  updateOrderStatus: (id: string, status: string) =>
    apiClient.post<ProductionOrder>(`/production/orders/${id}/update-status/`, { status }),
  listRecords: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<ProductionRecord>>("/production/records/", { params }),
  recordOutput: (payload: Record<string, unknown>) =>
    apiClient.post<ProductionRecord>("/production/records/", payload),
};

export const sensorsApi = {
  listDevices: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<MachineSensor>>("/sensors/devices/", { params }),
  createDevice: (payload: Record<string, unknown>) => apiClient.post<MachineSensor>("/sensors/devices/", payload),
  listReadings: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<SensorReading>>("/sensors/readings/", { params }),
  ingest: (payload: { sensor_code: string; value: number; source?: string }) =>
    apiClient.post<SensorReading>("/sensors/ingest/", payload),
  simulate: (factory?: string) => apiClient.post("/sensors/devices/simulate/", { factory }),
};

export const predictiveApi = {
  listModels: () => apiClient.get<PaginatedResponse<MLModelVersion>>("/predictive/models/"),
  listResults: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<PredictiveMaintenanceResult>>("/predictive/results/", { params }),
  train: (algorithm = "xgboost") => apiClient.post<MLModelVersion>("/predictive/train/", { algorithm }),
  predict: (machine_id?: string) => apiClient.post("/predictive/predict/", machine_id ? { machine_id } : {}),
};

export const costsApi = {
  summary: (params?: Record<string, unknown>) => apiClient.get("/costs/summary/", { params }),
  listRecords: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<ProductionCost>>("/costs/records/", { params }),
  createRecord: (payload: Record<string, unknown>) => apiClient.post<ProductionCost>("/costs/records/", payload),
  listEnergy: (params?: Record<string, unknown>) => apiClient.get("/costs/energy/", { params }),
};

export const qualityApi = {
  summary: (params?: Record<string, unknown>) => apiClient.get("/quality/summary/", { params }),
  listProducts: () => apiClient.get("/quality/products/"),
  listInspections: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<ProductInspection>>("/quality/inspections/", { params }),
  createInspection: (payload: Record<string, unknown>) =>
    apiClient.post<ProductInspection>("/quality/inspections/", payload),
  approveInspection: (id: string, approval_status: string) =>
    apiClient.post<ProductInspection>(`/quality/inspections/${id}/approve/`, { approval_status }),
  listDefects: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<DefectRecord>>("/quality/defects/", { params }),
  createDefect: (payload: Record<string, unknown>) => apiClient.post<DefectRecord>("/quality/defects/", payload),
};

export const downtimeApi = {
  summary: (params?: Record<string, unknown>) => apiClient.get("/downtime/summary/", { params }),
  listRecords: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<DowntimeRecord>>("/downtime/records/", { params }),
  createRecord: (payload: Record<string, unknown>) => apiClient.post<DowntimeRecord>("/downtime/records/", payload),
  listPredictions: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<DowntimePrediction>>("/downtime/predictions/", { params }),
  runPredictions: (machine_id?: string) => apiClient.post("/downtime/predict/", machine_id ? { machine_id } : {}),
};

export const maintenanceApi = {
  listWorkOrders: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<MaintenanceWorkOrder>>("/maintenance/work-orders/", { params }),
  createWorkOrder: (payload: Record<string, unknown>) =>
    apiClient.post<MaintenanceWorkOrder>("/maintenance/work-orders/", payload),
  completeWorkOrder: (id: string, payload: Record<string, unknown>) =>
    apiClient.post<MaintenanceWorkOrder>(`/maintenance/work-orders/${id}/complete/`, payload),
  listRequests: (params?: Record<string, unknown>) =>
    apiClient.get<PaginatedResponse<MaintenanceRequest>>("/maintenance/requests/", { params }),
  createRequest: (payload: Record<string, unknown>) =>
    apiClient.post<MaintenanceRequest>("/maintenance/requests/", payload),
  listFailures: () => apiClient.get("/maintenance/failures/"),
};

export const reportingApi = {
  dashboard: (params?: Record<string, unknown>) =>
    apiClient.get<ExecutiveDashboardData>("/reports/dashboard/", { params }),
  preview: (type: string, factory?: string) =>
    apiClient.get("/reports/preview/", { params: { type, factory } }),
  exportFile: (type: string, export_format: "csv" | "xlsx" | "pdf", factory?: string) =>
    apiClient.get("/reports/export/", {
      params: { type, export_format, factory },
      responseType: "blob",
    }),
};

export const notificationsApi = {
  list: () => apiClient.get<PaginatedResponse<NotificationItem>>("/notifications/"),
  markRead: (id: string) => apiClient.post(`/notifications/${id}/mark-read/`),
  markAllRead: () => apiClient.post("/notifications/mark-all-read/"),
};
