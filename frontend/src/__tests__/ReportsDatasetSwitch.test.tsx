import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { ReportsPage } from "../features/reporting/ReportsPage";
import { renderWithProviders } from "../test/testUtils";
import { factoriesApi, reportingApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    factoriesApi: { ...actual.factoriesApi, list: vi.fn() },
    reportingApi: { ...actual.reportingApi, preview: vi.fn() },
  };
});

describe("ReportsPage Dataset Switching", () => {
  it("requests new preview when report dataset changes", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(reportingApi.preview).mockResolvedValue({ data: { headers: ["Col"], rows: [] } } as never);

    renderWithProviders(<ReportsPage />);
    fireEvent.change(screen.getByLabelText("Select report dataset"), { target: { value: "downtime_analysis" } });
    await waitFor(() => expect(reportingApi.preview).toHaveBeenCalledWith("downtime_analysis", undefined));
  });
});
