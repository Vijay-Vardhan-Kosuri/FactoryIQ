import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { AdminPage } from "../features/admin/AdminPage";
import { renderWithProviders } from "../test/testUtils";
import { authApi, factoriesApi, rbacApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, listUsers: vi.fn() },
    rbacApi: { ...actual.rbacApi, listRoles: vi.fn(), listAuditLogs: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("AdminPage", () => {
  it("renders users, roles, and audit logs tabs", async () => {
    vi.mocked(authApi.listUsers).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "u1", email: "admin@factoryiq.io", username: "admin", first_name: "Elena", last_name: "Vance", full_name: "Elena Vance", employee_id: "E1", phone: "", job_title: "VP", department_name: "", is_active: true, is_staff: true, is_superuser: true, is_verified: true, last_login: null, created_at: "", roles: [], permissions: ["*"], assigned_factory_ids: [] }] } } as never);
    vi.mocked(rbacApi.listRoles).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(rbacApi.listAuditLogs).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AdminPage />);
    await waitFor(() => expect(screen.getByText("Elena Vance")).toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: "Audit Logs" }));
    expect(screen.getByText("Actor")).toBeInTheDocument();
  });
});
