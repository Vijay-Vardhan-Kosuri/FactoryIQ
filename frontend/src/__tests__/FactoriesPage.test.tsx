import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { FactoriesPage } from "../features/factories/FactoriesPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    factoriesApi: { ...actual.factoriesApi, list: vi.fn(), listLines: vi.fn(), listOperators: vi.fn() },
  };
});

describe("FactoriesPage", () => {
  it("switches between factories, lines, and operators tabs", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [{ id: "1", code: "FAC-1", name: "Detroit Plant", location: "Detroit", country: "US", timezone_name: "UTC", industry_type: "Auto", capacity_units_per_day: 1000, is_active: true, manager: null, manager_email: null, line_count: 2, machine_count: 5, created_at: "" }] } } as never);
    vi.mocked(factoriesApi.listLines).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.listOperators).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><FactoriesPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("Detroit Plant")).toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: "lines" }));
    expect(screen.getByText("Line Name")).toBeInTheDocument();
  });
});
