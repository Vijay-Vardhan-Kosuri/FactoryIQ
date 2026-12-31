import { describe, it, expect, vi } from "vitest";
import { screen, fireEvent, waitFor } from "@testing-library/react";
import { PredictiveMaintenancePage } from "../features/predictive/PredictiveMaintenancePage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { predictiveApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    predictiveApi: { ...actual.predictiveApi, listModels: vi.fn(), listResults: vi.fn(), predict: vi.fn() },
  };
});

describe("PredictiveMaintenancePage Scoring", () => {
  it("triggers fleet prediction when Run Fleet Predictions is clicked", async () => {
    vi.mocked(predictiveApi.listModels).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(predictiveApi.listResults).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);
    vi.mocked(predictiveApi.predict).mockResolvedValue({ data: [] } as never);

    renderWithProviders(<AuthProvider><PredictiveMaintenancePage /></AuthProvider>);
    fireEvent.click(screen.getByText("Run Fleet Predictions"));
    await waitFor(() => expect(predictiveApi.predict).toHaveBeenCalledTimes(1));
  });
});
