import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { RegisterPage } from "../features/auth/RegisterPage";
import { renderWithProviders } from "../test/testUtils";

describe("RegisterPage", () => {
  it("renders registration fields and sign-in link", () => {
    renderWithProviders(<RegisterPage />);
    expect(screen.getByText("Register Account")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create Account" })).toBeInTheDocument();
    expect(screen.getByText("Sign in")).toBeInTheDocument();
  });
});
