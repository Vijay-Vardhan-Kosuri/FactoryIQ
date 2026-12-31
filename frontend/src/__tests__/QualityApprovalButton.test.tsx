import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { QualityAnalysisPage } from "../features/quality/QualityAnalysisPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { authApi, factoriesApi, qualityApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, profile: vi.fn() },
    qualityApi: { ...actual.qualityApi, summary: vi.fn(), listInspections: vi.fn(), listProducts: vi.fn(), approveInspection: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("QualityAnalysisPage Approval Action", () => {
  it("approves pending inspection when Approve button is clicked", async () => {
    localStorage.setItem("access_token", "fake");
    vi.mocked(authApi.profile).mockResolvedValue({
      data: { id: "1", email: "q@t.io", username: "q", first_name: "Q", last_name: "I", full_name: "QI", employee_id: "", phone: "", job_title: "", department_name: "", is_active: true, is_staff: false, is_superuser: true, is_verified: true, last_login: null, created_at: "", roles: [], permissions: ["*"], assigned_factory_ids: [] },
    } as never);
    vi.mocked(qualityApi.summary).mockResolvedValue({ data: { total_inspected: 100, total_accepted: 95, total_rejected: 5, defect_rate_pct: 5, first_pass_yield_pct: 95, defect_distribution: [], by_factory: [] } } as never);
    vi.mocked(qualityApi.listInspections).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "insp-1", inspection_code: "INSP-1", product: "p1", product_name: "Gear", factory: "1", factory_name: "Det", inspected_units: 100, accepted_units: 95, rejected_units: 5, rework_units: 0, defect_rate_pct: 5, first_pass_yield_pct: 95, approval_status: "pending", scheduled_at: "" }] } } as never);
    vi.mocked(qualityApi.listProducts).mockResolvedValue({ data: { results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(qualityApi.approveInspection).mockResolvedValue({ data: {} } as never);

    renderWithProviders(<AuthProvider><QualityAnalysisPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByTitle("Approve")).toBeInTheDocument());
    fireEvent.click(screen.getByTitle("Approve"));
    await waitFor(() => expect(qualityApi.approveInspection).toHaveBeenCalledWith("insp-1", "approved"));
    localStorage.removeItem("access_token");
  });
});
