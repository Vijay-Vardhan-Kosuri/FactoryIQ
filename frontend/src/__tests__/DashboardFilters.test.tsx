import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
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

describe("ExecutiveDashboardPage Filters", () => {
  it("updates query when period filter changes", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(factoriesApi.listLines).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(reportingApi.dashboard).mockResolvedValue({
      data: {
        kpis: { total_factories: 1, active_production_lines: 2, total_machines: 4, operational_machines: 4, machines_under_maintenance: 0, production_output_today: 100, total_produced_period: 500, target_achievement_pct: 90, oee_pct: 85, machine_utilization_pct: 100, total_downtime_hours: 1, defect_rate_pct: 1, production_cost: 5000, maintenance_expenses: 200, critical_alerts_count: 0, unread_notifications: 0 },
        production_by_factory: [],
        critical_alerts: [],
        recent_activities: [],
      },
    } as never);

    renderWithProviders(<ExecutiveDashboardPage />);
    await waitFor(() => expect(screen.getByText("Period: monthly")).toBeInTheDocument());
    fireEvent.change(screen.getByLabelText("Filter by time period"), { target: { value: "weekly" } });
    await waitFor(() => expect(screen.getByText("Period: weekly")).toBeInTheDocument());
  });
});
