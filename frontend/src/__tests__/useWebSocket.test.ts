import { describe, it, expect } from "vitest";
import { renderHook } from "@testing-library/react";
import { useWebSocket } from "../hooks/useWebSocket";

describe("useWebSocket", () => {
  it("returns disconnected state when disabled", () => {
    const { result } = renderHook(() => useWebSocket("/production/", undefined, false));
    expect(result.current.connected).toBe(false);
  });
});
