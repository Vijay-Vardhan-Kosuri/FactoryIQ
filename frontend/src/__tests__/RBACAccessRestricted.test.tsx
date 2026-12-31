import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { AuthProvider } from "../context/AuthContext";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { renderWithProviders } from "../test/testUtils";
import { authApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    authApi: { ...actual.authApi, profile: vi.fn() },
  };
});

describe("RBAC ProtectedRoute Access Restricted", () => {
  it("shows Access Restricted when authenticated user lacks permission", async () => {
    localStorage.setItem("access_token", "fake-token");
    vi.mocked(authApi.profile).mockResolvedValue({
      data: {
        id: "1", email: "op@test.io", username: "op", first_name: "Op", last_name: "1",
        full_name: "Op 1", employee_id: "", phone: "", job_title: "", department_name: "",
        is_active: true, is_staff: false, is_superuser: false, is_verified: true,
        last_login: null, created_at: "", roles: [], permissions: ["production.view"], assigned_factory_ids: [],
      },
    } as never);

    renderWithProviders(
      <AuthProvider>
        <ProtectedRoute permission="users.manage">
          <div>Admin Panel</div>
        </ProtectedRoute>
      </AuthProvider>
    );
    await waitFor(() => expect(screen.getByText("Access Restricted")).toBeInTheDocument());
    localStorage.removeItem("access_token");
  });
});
