import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { StatCard } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("StatCard", () => {
  it("renders label, value, and sublabel", () => {
    renderWithProviders(<StatCard label="OEE Score" value="88.5%" sublabel="Utilization: 92%" />);
    expect(screen.getByText("OEE Score")).toBeInTheDocument();
    expect(screen.getByText("88.5%")).toBeInTheDocument();
    expect(screen.getByText("Utilization: 92%")).toBeInTheDocument();
  });
});
