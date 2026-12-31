import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { MachinesPage } from "../features/machines/MachinesPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, machinesApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    machinesApi: { ...actual.machinesApi, list: vi.fn(), analytics: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("MachinesPage", () => {
  it("renders machine telemetry rows", async () => {
    vi.mocked(machinesApi.list).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "m1", machine_code: "MCH-101", name: "Fanuc Mill", category: "cnc_mill", manufacturer: "Fanuc", model_number: "F1", serial_number: "S1", installation_date: "2024-01-01", factory: "1", factory_name: "Detroit", production_line: null, line_name: null, status: "running", operating_hours: 1200, rated_capacity_per_hour: 60, temperature: 55, vibration: 1.2, pressure: 6.5, energy_consumption_kwh: 500, last_maintenance_date: null }] } } as never);
    vi.mocked(machinesApi.analytics).mockResolvedValue({ data: [] } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><MachinesPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("MCH-101")).toBeInTheDocument());
  });
});
