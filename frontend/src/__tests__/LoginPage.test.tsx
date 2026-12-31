import { describe, it, expect } from "vitest";
import { screen, fireEvent } from "@testing-library/react";
import { LoginPage } from "../features/auth/LoginPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";

describe("LoginPage", () => {
  it("renders login form and quick-fill demo buttons", () => {
    renderWithProviders(
      <AuthProvider>
        <LoginPage />
      </AuthProvider>
    );
    expect(screen.getByText("FactoryIQ Platform")).toBeInTheDocument();
    const demoBtn = screen.getByText("Super Admin");
    fireEvent.click(demoBtn);
    const emailInput = screen.getByLabelText("Work Email") as HTMLInputElement;
    expect(emailInput.value).toBe("admin@factoryiq.io");
  });
});
