import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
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

describe("ReportsPage", () => {
  it("renders export buttons and preview table", async () => {
    vi.mocked(factoriesApi.list).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(reportingApi.preview).mockResolvedValue({
      data: { headers: ["Order Number", "Status"], rows: [["PO-1001", "completed"]] },
    } as never);

    renderWithProviders(<ReportsPage />);
    await waitFor(() => expect(screen.getByText("PO-1001")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /CSV/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Excel/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /PDF/i })).toBeInTheDocument();
  });
});
