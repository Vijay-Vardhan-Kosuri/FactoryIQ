import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { MaintenancePage } from "../features/maintenance/MaintenancePage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { authApi, factoriesApi, machinesApi, maintenanceApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, profile: vi.fn() },
    maintenanceApi: { ...actual.maintenanceApi, listWorkOrders: vi.fn(), listRequests: vi.fn(), completeWorkOrder: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
    machinesApi: { ...actual.machinesApi, list: vi.fn() },
  };
});

describe("MaintenancePage Complete Work Order", () => {
  it("calls completeWorkOrder when Complete button is clicked", async () => {
    localStorage.setItem("access_token", "fake");
    vi.mocked(authApi.profile).mockResolvedValue({
      data: { id: "1", email: "m@t.io", username: "m", first_name: "M", last_name: "E", full_name: "ME", employee_id: "", phone: "", job_title: "", department_name: "", is_active: true, is_staff: false, is_superuser: true, is_verified: true, last_login: null, created_at: "", roles: [], permissions: ["*"], assigned_factory_ids: [] },
    } as never);
    vi.mocked(maintenanceApi.listWorkOrders).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "wo-1", work_order_number: "WO-10", factory: "1", factory_name: "Det", machine: "m1", machine_code: "M1", machine_name: "Mill", title: "Fix", description: "", maintenance_type: "corrective", priority: "high", status: "open", scheduled_date: "2026-01-01", estimated_cost: "100", actual_cost: "0", spare_parts_used: [], assigned_to_email: null }] } } as never);
    vi.mocked(maintenanceApi.listRequests).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(machinesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(maintenanceApi.completeWorkOrder).mockResolvedValue({ data: {} } as never);

    renderWithProviders(<AuthProvider><MaintenancePage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("Complete")).toBeInTheDocument());
    fireEvent.click(screen.getByText("Complete"));
    await waitFor(() => expect(maintenanceApi.completeWorkOrder).toHaveBeenCalledWith("wo-1", expect.any(Object)));
    localStorage.removeItem("access_token");
  });
});
