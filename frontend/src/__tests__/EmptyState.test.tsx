import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { EmptyState } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("EmptyState", () => {
  it("displays title, description, and optional action", () => {
    renderWithProviders(
      <EmptyState title="No Work Orders" description="Create your first work order" action={<button>Create</button>} />
    );
    expect(screen.getByText("No Work Orders")).toBeInTheDocument();
    expect(screen.getByText("Create your first work order")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create" })).toBeInTheDocument();
  });
});
