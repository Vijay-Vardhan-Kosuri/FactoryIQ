import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { AppLayout } from "../components/layout/AppLayout";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { authApi, notificationsApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, profile: vi.fn() },
    notificationsApi: { ...actual.notificationsApi, list: vi.fn() },
  };
});

describe("Sidebar RBAC Navigation Visibility", () => {
  it("hides Admin & RBAC link for non-admin roles", async () => {
    localStorage.setItem("access_token", "fake-token");
    vi.mocked(authApi.profile).mockResolvedValue({
      data: {
        id: "1", email: "qi@test.io", username: "qi", first_name: "QA", last_name: "Insp",
        full_name: "QA Insp", employee_id: "", phone: "", job_title: "", department_name: "",
        is_active: true, is_staff: false, is_superuser: false, is_verified: true,
        last_login: null, created_at: "", roles: [{ id: "r1", code: "quality_inspector", name: "Quality Inspector", factory_id: null, factory_name: null, department_id: null }],
        permissions: ["dashboard.view", "quality.view"], assigned_factory_ids: [],
      },
    } as never);
    vi.mocked(notificationsApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(
      <AuthProvider>
        <AppLayout />
      </AuthProvider>
    );
    await waitFor(() => expect(screen.getByText("Quality & Defects")).toBeInTheDocument());
    expect(screen.queryByText("Admin & RBAC")).not.toBeInTheDocument();
    localStorage.removeItem("access_token");
  });
});
