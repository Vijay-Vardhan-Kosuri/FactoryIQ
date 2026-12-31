export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface UserRoleInfo {
  id: string;
  code: string;
  name: string;
  factory_id: string | null;
  factory_name: string | null;
  department_id: string | null;
}

export interface User {
  id: string;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  employee_id: string;
  phone: string;
  job_title: string;
  department_name: string;
  is_active: boolean;
  is_staff: boolean;
  is_superuser: boolean;
  is_verified: boolean;
  last_login: string | null;
  created_at: string;
  roles: UserRoleInfo[];
  permissions: string[];
  assigned_factory_ids: string[];
}

export interface Permission {
  id: string;
  code: string;
  name: string;
  module: string;
  description: string;
}

export interface Role {
  id: string;
  code: string;
  name: string;
  description: string;
  is_system_role: boolean;
  permissions: Permission[];
}

export interface UserRoleAssignment {
  id: string;
  user: string;
  user_email: string;
  role: string;
  role_code: string;
  role_name: string;
  factory: string | null;
  factory_name: string | null;
  department: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AuditLog {
  id: string;
  actor: string | null;
  actor_email: string | null;
  action: string;
  module: string;
  target_type: string;
  target_id: string;
  details: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
}

export interface SystemConfiguration {
  id: string;
  key: string;
  value: Record<string, unknown>;
  description: string;
  is_sensitive: boolean;
  updated_at: string;
}

export interface Factory {
  id: string;
  code: string;
  name: string;
  location: string;
  country: string;
  timezone_name: string;
  industry_type: string;
  capacity_units_per_day: number;
  is_active: boolean;
  manager: string | null;
  manager_email: string | null;
  line_count: number;
  machine_count: number;
  created_at: string;
}

export interface Department {
  id: string;
  factory: string;
  factory_name: string;
  code: string;
  name: string;
  description: string;
}

export interface ProductionLine {
  id: string;
  factory: string;
  factory_name: string;
  department: string | null;
  department_name: string | null;
  code: string;
  name: string;
  status: "active" | "idle" | "maintenance" | "offline";
  target_units_per_hour: number;
  machine_count: number;
}

export interface Shift {
  id: string;
  factory: string;
  factory_name: string;
  code: string;
  name: string;
  start_time: string;
  end_time: string;
  is_active: boolean;
}

export interface Operator {
  id: string;
  employee_code: string;
  full_name: string;
  factory: string;
  factory_name: string;
  assigned_line: string | null;
  line_name: string | null;
  shift: string | null;
  shift_name: string | null;
  skill_level: string;
  is_active: boolean;
}

export interface Machine {
  id: string;
  machine_code: string;
  name: string;
  category: string;
  manufacturer: string;
  model_number: string;
  serial_number: string;
  installation_date: string;
  factory: string;
  factory_name: string;
  production_line: string | null;
  line_name: string | null;
  status: "running" | "idle" | "under_maintenance" | "breakdown" | "offline";
  operating_hours: number;
  rated_capacity_per_hour: number;
  temperature: number;
  vibration: number;
  pressure: number;
  energy_consumption_kwh: number;
  last_maintenance_date: string | null;
}

export interface MachineOEE {
  machine_id: string;
  machine_code: string;
  machine_name: string;
  status: string;
  availability_pct: number;
  performance_pct: number;
  quality_pct: number;
  oee_pct: number;
  utilization_pct: number;
  downtime_hours: number;
  total_units: number;
  energy_consumption_kwh: number;
}

export interface ProductionOrder {
  id: string;
  order_number: string;
  product_name: string;
  product_sku: string;
  factory: string;
  factory_name: string;
  production_line: string;
  line_name: string;
  target_quantity: number;
  produced_quantity: number;
  wip_inventory: number;
  completion_percentage: number;
  status: "scheduled" | "in_progress" | "paused" | "completed" | "delayed" | "cancelled";
  priority: "low" | "medium" | "high" | "urgent";
  scheduled_start: string;
  scheduled_end: string;
  assigned_operator: string | null;
  operator_name: string | null;
  is_bottleneck: boolean;
  notes: string;
}

export interface ProductionRecord {
  id: string;
  production_order: string;
  order_number: string;
  factory: string;
  production_line: string;
  line_name: string;
  quantity_produced: number;
  quantity_defective: number;
  wip_units: number;
  recorded_at: string;
  is_simulated: boolean;
}

export interface MachineSensor {
  id: string;
  sensor_code: string;
  name: string;
  sensor_type: string;
  machine: string;
  machine_code: string;
  machine_name: string;
  factory: string;
  factory_name: string;
  unit: string;
  min_threshold: number;
  max_threshold: number;
  connectivity_status: "online" | "offline" | "degraded";
  mqtt_topic: string;
  last_reading_at: string | null;
  is_simulated: boolean;
}

export interface SensorReading {
  id: string;
  sensor: string;
  sensor_code: string;
  sensor_type: string;
  machine: string;
  machine_code: string;
  value: number;
  unit: string;
  is_anomaly: boolean;
  is_simulated: boolean;
  source: string;
  recorded_at: string;
}

export interface MLModelVersion {
  id: string;
  name: string;
  version: string;
  algorithm: string;
  task_type: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  rmse: number | null;
  training_samples: number;
  is_active: boolean;
  created_at: string;
}

export interface PredictiveMaintenanceResult {
  id: string;
  machine: string;
  machine_code: string;
  machine_name: string;
  factory_name: string;
  model_version_label: string;
  health_score: number;
  failure_probability: number;
  risk_level: "low" | "medium" | "high" | "critical";
  estimated_rul_hours: number | null;
  confidence_score: number;
  recommended_priority: string;
  recommendation_text: string;
  supporting_indicators: Record<string, number>;
  is_simulated_data: boolean;
  disclaimer: string;
  predicted_at: string;
}

export interface ProductionCost {
  id: string;
  factory: string;
  factory_name: string;
  production_line: string | null;
  line_name: string | null;
  period_date: string;
  raw_material_cost: string;
  labor_cost: string;
  electricity_cost: string;
  machine_operating_cost: string;
  maintenance_cost: string;
  overhead_cost: string;
  estimated_total_cost: string;
  units_produced: number;
  actual_total_cost: number;
  cost_per_unit: number;
  cost_variance: number;
}

export interface ProductInspection {
  id: string;
  inspection_code: string;
  product: string;
  product_name: string;
  factory: string;
  factory_name: string;
  inspected_units: number;
  accepted_units: number;
  rejected_units: number;
  rework_units: number;
  defect_rate_pct: number;
  first_pass_yield_pct: number;
  approval_status: "pending" | "approved" | "rejected";
  scheduled_at: string;
}

export interface DefectRecord {
  id: string;
  inspection: string;
  factory: string;
  factory_name: string;
  product: string;
  product_name: string;
  category: string;
  severity: string;
  quantity: number;
  description: string;
  root_cause: string;
  corrective_action: string;
  created_at: string;
}

export interface DowntimeRecord {
  id: string;
  factory: string;
  factory_name: string;
  machine: string;
  machine_code: string;
  machine_name: string;
  downtime_type: string;
  root_cause_category: string;
  start_time: string;
  end_time: string | null;
  duration_minutes: number;
  estimated_cost: string;
  root_cause_notes: string;
}

export interface DowntimePrediction {
  id: string;
  machine: string;
  machine_code: string;
  machine_name: string;
  factory_name: string;
  downtime_probability: number;
  risk_level: string;
  estimated_downtime_cost: string;
  primary_risk_factor: string;
  recommended_action: string;
  is_simulated_data: boolean;
  predicted_at: string;
}

export interface MaintenanceWorkOrder {
  id: string;
  work_order_number: string;
  factory: string;
  factory_name: string;
  machine: string;
  machine_code: string;
  machine_name: string;
  title: string;
  description: string;
  maintenance_type: string;
  priority: string;
  status: string;
  scheduled_date: string;
  estimated_cost: string;
  actual_cost: string;
  spare_parts_used: string[];
  assigned_to_email: string | null;
}

export interface MaintenanceRequest {
  id: string;
  request_code: string;
  factory: string;
  factory_name: string;
  machine: string;
  machine_code: string;
  title: string;
  description: string;
  priority: string;
  status: string;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  severity: "info" | "warning" | "critical";
  category: string;
  is_read: boolean;
  created_at: string;
}

export interface ExecutiveDashboardData {
  kpis: {
    total_factories: number;
    active_production_lines: number;
    total_machines: number;
    operational_machines: number;
    machines_under_maintenance: number;
    production_output_today: number;
    total_produced_period: number;
    target_achievement_pct: number;
    oee_pct: number;
    machine_utilization_pct: number;
    total_downtime_hours: number;
    defect_rate_pct: number;
    production_cost: number;
    maintenance_expenses: number;
    critical_alerts_count: number;
    unread_notifications: number;
  };
  production_by_factory: Array<{ factory: string; produced: number; defective: number }>;
  critical_alerts: Array<{
    id: string;
    machine_code: string;
    machine_name: string;
    risk_level: string;
    failure_probability: number;
    recommendation: string;
    predicted_at: string;
  }>;
  recent_activities: Array<{
    id: string;
    action: string;
    module: string;
    actor: string;
    created_at: string;
  }>;
}
