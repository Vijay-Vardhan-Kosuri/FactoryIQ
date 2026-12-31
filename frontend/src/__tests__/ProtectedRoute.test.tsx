import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";

describe("ProtectedRoute", () => {
  it("redirects unauthenticated users away from protected content", () => {
    localStorage.removeItem("access_token");
    renderWithProviders(
      <AuthProvider>
        <ProtectedRoute permission="dashboard.view">
          <div>Secret Dashboard</div>
        </ProtectedRoute>
      </AuthProvider>
    );
    expect(screen.queryByText("Secret Dashboard")).not.toBeInTheDocument();
  });
});
