import { describe, it, expect } from "vitest";
import { formatCurrency, formatNumber, getStatusColor } from "../utils/formatters";

describe("formatters utility", () => {
  it("formats currency and numbers accurately", () => {
    expect(formatCurrency(12500.5)).toBe("$12,500.50");
    expect(formatCurrency("bad")).toBe("$0.00");
    expect(formatNumber(45000)).toBe("45,000");
  });

  it("maps statuses to expected badge color classes", () => {
    expect(getStatusColor("running")).toContain("emerald");
    expect(getStatusColor("critical")).toContain("rose");
    expect(getStatusColor("idle")).toContain("amber");
  });
});
