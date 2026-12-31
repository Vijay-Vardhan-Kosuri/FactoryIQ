import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { ExecutiveDashboardPage } from "../features/dashboard/ExecutiveDashboardPage";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, reportingApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    factoriesApi: { ...actual.factoriesApi, list: vi.fn(), listLines: vi.fn() },
    reportingApi: { ...actual.reportingApi, dashboard: vi.fn() },
  };
});

describe("ExecutiveDashboardPage Error State", () => {
  it("displays retryable error banner when API fails", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.listLines).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(reportingApi.dashboard).mockRejectedValue(new Error("500 Server Error"));

    renderWithProviders(<ExecutiveDashboardPage />);
    await waitFor(() => expect(screen.getByText("Failed to load executive dashboard.")).toBeInTheDocument());
  });
});
