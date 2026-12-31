import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { CostAnalysisPage } from "../features/cost/CostAnalysisPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { costsApi, factoriesApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    costsApi: { ...actual.costsApi, summary: vi.fn(), listRecords: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("CostAnalysisPage", () => {
  it("renders cost summary cards", async () => {
    vi.mocked(costsApi.summary).mockResolvedValue({
      data: { total_actual_cost: 50000, total_estimated_cost: 48000, cost_variance: 2000, avg_cost_per_unit: 25, total_kwh: 4200, breakdown: { raw_material: 20000, labor: 12000, electricity: 5000, machine_operating: 6000, maintenance: 4000, overhead: 3000 }, by_factory: [] },
    } as never);
    vi.mocked(costsApi.listRecords).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><CostAnalysisPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("$50,000.00")).toBeInTheDocument());
  });
});
