import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { LoginPage } from "../features/auth/LoginPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";

describe("LoginPage Validation", () => {
  it("shows validation errors when submitting empty form", async () => {
    renderWithProviders(
      <AuthProvider>
        <LoginPage />
      </AuthProvider>
    );
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
    await waitFor(() => expect(screen.getByText("Enter a valid email address")).toBeInTheDocument());
  });
});
