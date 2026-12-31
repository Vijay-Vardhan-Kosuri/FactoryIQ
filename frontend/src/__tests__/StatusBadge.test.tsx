import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { StatusBadge } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("StatusBadge", () => {
  it("formats underscore statuses into readable text", () => {
    renderWithProviders(<StatusBadge status="under_maintenance" />);
    expect(screen.getByText("under maintenance")).toBeInTheDocument();
  });

  it("applies critical styling for breakdown status", () => {
    renderWithProviders(<StatusBadge status="breakdown" />);
    const badge = screen.getByText("breakdown");
    expect(badge.className).toContain("rose");
  });
});
