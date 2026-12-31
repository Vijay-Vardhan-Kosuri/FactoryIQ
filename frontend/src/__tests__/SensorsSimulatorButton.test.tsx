import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { SensorsPage } from "../features/sensors/SensorsPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { authApi, sensorsApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, profile: vi.fn() },
    sensorsApi: { ...actual.sensorsApi, listDevices: vi.fn(), listReadings: vi.fn(), simulate: vi.fn() },
  };
});

describe("SensorsPage Simulator Action", () => {
  it("calls sensorsApi.simulate when Run IoT Simulator is clicked", async () => {
    localStorage.setItem("access_token", "fake");
    vi.mocked(authApi.profile).mockResolvedValue({
      data: { id: "1", email: "e@t.io", username: "e", first_name: "E", last_name: "T", full_name: "ET", employee_id: "", phone: "", job_title: "", department_name: "", is_active: true, is_staff: false, is_superuser: true, is_verified: true, last_login: null, created_at: "", roles: [], permissions: ["*"], assigned_factory_ids: [] },
    } as never);
    vi.mocked(sensorsApi.listDevices).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(sensorsApi.listReadings).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(sensorsApi.simulate).mockResolvedValue({ data: { simulated_count: 5 } } as never);

    renderWithProviders(<AuthProvider><SensorsPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("Run IoT Simulator")).toBeInTheDocument());
    fireEvent.click(screen.getByText("Run IoT Simulator"));
    await waitFor(() => expect(sensorsApi.simulate).toHaveBeenCalledTimes(1));
    localStorage.removeItem("access_token");
  });
});
