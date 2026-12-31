import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { LoadingSpinner } from "../components/common";
import { renderWithProviders } from "../test/testUtils";

describe("LoadingSpinner", () => {
  it("renders custom loading message", () => {
    renderWithProviders(<LoadingSpinner label="Fetching telemetry..." />);
    expect(screen.getByText("Fetching telemetry...")).toBeInTheDocument();
  });
});
