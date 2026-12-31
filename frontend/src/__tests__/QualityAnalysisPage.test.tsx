import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { QualityAnalysisPage } from "../features/quality/QualityAnalysisPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, qualityApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    qualityApi: { ...actual.qualityApi, summary: vi.fn(), listInspections: vi.fn(), listProducts: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
  };
});

describe("QualityAnalysisPage", () => {
  it("renders defect rate and first-pass yield KPIs", async () => {
    vi.mocked(qualityApi.summary).mockResolvedValue({
      data: { total_inspected: 1000, total_accepted: 970, total_rejected: 30, defect_rate_pct: 3.0, first_pass_yield_pct: 95.5, defect_distribution: [], by_factory: [] },
    } as never);
    vi.mocked(qualityApi.listInspections).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(qualityApi.listProducts).mockResolvedValue({ data: { results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><QualityAnalysisPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("95.5%")).toBeInTheDocument());
  });
});
