import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { SensorsPage } from "../features/sensors/SensorsPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { sensorsApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    sensorsApi: { ...actual.sensorsApi, listDevices: vi.fn(), listReadings: vi.fn() },
  };
});

describe("SensorsPage", () => {
  it("displays registered sensors and telemetry stream", async () => {
    vi.mocked(sensorsApi.listDevices).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "s1", sensor_code: "SNS-101", name: "Temp", sensor_type: "temperature", machine: "m1", machine_code: "MCH-101", machine_name: "Mill", factory: "1", factory_name: "Detroit", unit: "°C", min_threshold: 20, max_threshold: 80, connectivity_status: "online", mqtt_topic: "", last_reading_at: null, is_simulated: true }] } } as never);
    vi.mocked(sensorsApi.listReadings).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><SensorsPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("SNS-101")).toBeInTheDocument());
  });
});
