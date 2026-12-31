import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { ProfilePage } from "../features/auth/ProfilePage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";

describe("ProfilePage", () => {
  it("renders profile details and password change form", () => {
    renderWithProviders(
      <AuthProvider>
        <ProfilePage />
      </AuthProvider>
    );
    expect(screen.getByText("User Profile & Security")).toBeInTheDocument();
    expect(screen.getByText("Change Password")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Update Password" })).toBeInTheDocument();
  });
});
