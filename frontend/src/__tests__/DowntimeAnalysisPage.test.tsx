import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { DowntimeAnalysisPage } from "../features/downtime/DowntimeAnalysisPage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { downtimeApi, machinesApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    downtimeApi: { ...actual.downtimeApi, summary: vi.fn(), listRecords: vi.fn(), listPredictions: vi.fn() },
    machinesApi: { ...actual.machinesApi, list: vi.fn() },
  };
});

describe("DowntimeAnalysisPage", () => {
  it("renders downtime summary stats", async () => {
    vi.mocked(downtimeApi.summary).mockResolvedValue({
      data: { total_downtime_hours: 14.5, total_estimated_cost: 6400, incident_count: 5, by_root_cause: [] },
    } as never);
    vi.mocked(downtimeApi.listRecords).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(downtimeApi.listPredictions).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(machinesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><DowntimeAnalysisPage /></AuthProvider>);
    await waitFor(() => expect(screen.getByText("14.5 hrs")).toBeInTheDocument());
  });
});
