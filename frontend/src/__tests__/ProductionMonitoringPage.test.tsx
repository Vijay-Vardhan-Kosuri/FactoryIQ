import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { ProductionMonitoringPage } from "../features/production/ProductionMonitoringPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, productionApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    productionApi: { ...actual.productionApi, summary: vi.fn(), listOrders: vi.fn() },
    factoriesApi: { ...actual.factoriesApi, list: vi.fn(), listLines: vi.fn() },
  };
});

describe("ProductionMonitoringPage", () => {
  it("renders production summary KPIs and orders table", async () => {
    vi.mocked(productionApi.summary).mockResolvedValue({
      data: { produced_today: 500, target_today: 600, target_achievement_pct: 83.3, active_orders: 4, wip_inventory: 90, bottleneck_orders: 1, delayed_orders: 0, hourly_output: [], shift_wise: [] },
    } as never);
    vi.mocked(productionApi.listOrders).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.listLines).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><ProductionMonitoringPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("83.3%")).toBeInTheDocument());
  });
});
