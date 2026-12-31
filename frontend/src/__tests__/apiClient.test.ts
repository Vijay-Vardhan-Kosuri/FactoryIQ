import { describe, it, expect } from "vitest";
import { getApiErrorMessage } from "../api/client";

describe("getApiErrorMessage", () => {
  it("extracts message from Error instances and falls back cleanly", () => {
    expect(getApiErrorMessage(new Error("Timeout"))).toBe("Timeout");
    expect(getApiErrorMessage("unknown", "Fallback")).toBe("Fallback");
  });
});
