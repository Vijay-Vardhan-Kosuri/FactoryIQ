import { describe, it, expect } from "vitest";
import { productionOrderSchema, productionOutputSchema, workOrderSchema, changePasswordSchema } from "../schemas";

describe("Production & Maintenance Zod schemas", () => {
  it("rejects invalid quantities and accepts valid payloads", () => {
    expect(productionOutputSchema.safeParse({ production_order: "1", quantity_produced: 0, quantity_defective: 0, wip_units: 0 }).success).toBe(false);
    expect(productionOrderSchema.safeParse({ order_number: "PO-1", product_name: "Gear", product_sku: "S1", factory: "1", production_line: "1", target_quantity: 50, priority: "high" }).success).toBe(true);
    expect(workOrderSchema.safeParse({ work_order_number: "WO-1", factory: "1", machine: "1", title: "Preventive PM", maintenance_type: "preventive", priority: "medium", estimated_cost: 200 }).success).toBe(true);
    expect(changePasswordSchema.safeParse({ old_password: "old", new_password: "short" }).success).toBe(false);
  });
});
