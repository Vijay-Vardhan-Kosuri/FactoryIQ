import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { RegisterPage } from "../features/auth/RegisterPage";
import { renderWithProviders } from "../test/testUtils";

describe("RegisterPage Validation", () => {
  it("shows validation errors on empty submit", async () => {
    renderWithProviders(<RegisterPage />);
    fireEvent.click(screen.getByRole("button", { name: "Create Account" }));
    await waitFor(() => expect(screen.getByText("First name required")).toBeInTheDocument());
  });
});
