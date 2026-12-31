import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

export const registerSchema = z.object({
  email: z.string().email("Valid email required"),
  username: z.string().min(3, "Username must be at least 3 characters"),
  password: z.string().min(8, "Password must be at least 8 characters"),
  first_name: z.string().min(1, "First name required"),
  last_name: z.string().min(1, "Last name required"),
  job_title: z.string().optional(),
});

export const changePasswordSchema = z.object({
  old_password: z.string().min(1, "Current password is required"),
  new_password: z.string().min(8, "New password must be at least 8 characters"),
});

export const factorySchema = z.object({
  code: z.string().min(2, "Factory code required"),
  name: z.string().min(2, "Factory name required"),
  location: z.string().min(2, "Location required"),
  country: z.string().min(2, "Country required"),
  industry_type: z.string().min(2, "Industry type required"),
  capacity_units_per_day: z.coerce.number().min(1, "Capacity must be positive"),
});

export const machineSchema = z.object({
  machine_code: z.string().min(2, "Machine code required"),
  name: z.string().min(2, "Machine name required"),
  category: z.string().min(2),
  manufacturer: z.string().min(2, "Manufacturer required"),
  installation_date: z.string().min(4, "Installation date required"),
  factory: z.string().min(1, "Factory is required"),
  production_line: z.string().optional(),
  rated_capacity_per_hour: z.coerce.number().min(1),
});

export const productionOrderSchema = z.object({
  order_number: z.string().min(3, "Order number required"),
  product_name: z.string().min(2, "Product name required"),
  product_sku: z.string().min(2, "Product SKU required"),
  factory: z.string().min(1, "Factory required"),
  production_line: z.string().min(1, "Production line required"),
  target_quantity: z.coerce.number().min(1, "Target must be >= 1"),
  priority: z.enum(["low", "medium", "high", "urgent"]),
});

export const productionOutputSchema = z.object({
  production_order: z.string().min(1, "Select a production order"),
  quantity_produced: z.coerce.number().min(1, "Quantity must be >= 1"),
  quantity_defective: z.coerce.number().min(0),
  wip_units: z.coerce.number().min(0),
});

export const workOrderSchema = z.object({
  work_order_number: z.string().min(3, "Work order number required"),
  factory: z.string().min(1, "Factory required"),
  machine: z.string().min(1, "Machine required"),
  title: z.string().min(3, "Title required"),
  maintenance_type: z.enum(["preventive", "corrective", "predictive"]),
  priority: z.enum(["low", "medium", "high", "critical"]),
  estimated_cost: z.coerce.number().min(0),
});
