import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { MaintenancePage } from "../features/maintenance/MaintenancePage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, machinesApi, maintenanceApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    maintenanceApi: { ...actual.maintenanceApi, listWorkOrders: vi.fn(), listRequests: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
    machinesApi: { ...actual.machinesApi, list: vi.fn() },
  };
});

describe("MaintenancePage", () => {
  it("switches between Work Orders and Maintenance Requests tabs", async () => {
    vi.mocked(maintenanceApi.listWorkOrders).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "w1", work_order_number: "WO-701", factory: "1", factory_name: "Detroit", machine: "m1", machine_code: "MCH-1", machine_name: "Mill", title: "Calibration", description: "", maintenance_type: "preventive", priority: "medium", status: "open", scheduled_date: "2026-01-01", estimated_cost: "500", actual_cost: "0", spare_parts_used: [], assigned_to_email: null }] } } as never);
    vi.mocked(maintenanceApi.listRequests).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(machinesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><MaintenancePage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("WO-701")).toBeInTheDocument());
    fireEvent.click(screen.getByText(/Maintenance Requests/));
    expect(screen.getByText("Request #")).toBeInTheDocument();
  });
});
