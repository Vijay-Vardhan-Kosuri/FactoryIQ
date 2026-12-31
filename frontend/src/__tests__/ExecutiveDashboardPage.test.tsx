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
    reportingApi: { ...actual.reportingApi, dashboard: vi.fn(), exportFile: vi.fn() },
  };
});

describe("ExecutiveDashboardPage", () => {
  it("renders KPIs and period filter from API response", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 1, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.listLines).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(reportingApi.dashboard).mockResolvedValue({
      data: {
        kpis: {
          total_factories: 3, active_production_lines: 6, total_machines: 15, operational_machines: 12,
          machines_under_maintenance: 3, production_output_today: 1240, total_produced_period: 18500,
          target_achievement_pct: 94.2, oee_pct: 86.4, machine_utilization_pct: 80.0,
          total_downtime_hours: 12.5, defect_rate_pct: 1.8, production_cost: 145000,
          maintenance_expenses: 8500, critical_alerts_count: 2, unread_notifications: 4,
        },
        production_by_factory: [{ factory: "Detroit", produced: 900, defective: 12 }],
        critical_alerts: [],
        recent_activities: [],
      },
    } as never);

    renderWithProviders(<ExecutiveDashboardPage />);
    await waitFor(() => expect(screen.getByText("86.4%")).toBeInTheDocument());
    expect(screen.getByText("Executive Operations Dashboard")).toBeInTheDocument();
  });
});
