import { describe, it, expect } from "vitest";
import { loginSchema, factorySchema, machineSchema } from "../schemas";

describe("Zod validation schemas", () => {
  it("validates login, factory, and machine payloads", () => {
    expect(loginSchema.safeParse({ email: "bad", password: "123" }).success).toBe(false);
    expect(loginSchema.safeParse({ email: "a@b.com", password: "Password1" }).success).toBe(true);
    expect(factorySchema.safeParse({ code: "F1", name: "Plant 1", location: "MI", country: "US", industry_type: "Auto", capacity_units_per_day: 100 }).success).toBe(true);
    expect(machineSchema.safeParse({ machine_code: "M1", name: "Mill", category: "cnc_mill", manufacturer: "Haas", installation_date: "2025-01-01", factory: "1", rated_capacity_per_hour: 50 }).success).toBe(true);
  });
});
