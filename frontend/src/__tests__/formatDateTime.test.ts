import { describe, it, expect } from "vitest";
import { formatDateTime } from "../utils/formatters";

describe("formatDateTime", () => {
  it("formats valid ISO timestamps and handles null/empty gracefully", () => {
    expect(formatDateTime(null)).toBe("—");
    expect(formatDateTime(undefined)).toBe("—");
    expect(formatDateTime("2026-05-10T14:30:00Z")).toContain("May");
  });
});
