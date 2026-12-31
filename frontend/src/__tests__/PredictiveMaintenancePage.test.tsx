import { describe, it, expect, vi } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import { PredictiveMaintenancePage } from "../features/predictive/PredictiveMaintenancePage";
import { AuthProvider } from "../context/AuthContext";
import { renderWithProviders } from "../test/testUtils";
import { predictiveApi } from "../api/services";

vi.mock("../api/services", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api/services")>();
  return {
    ...actual,
    predictiveApi: { ...actual.predictiveApi, listModels: vi.fn(), listResults: vi.fn() },
  };
});

describe("PredictiveMaintenancePage", () => {
  it("shows ML disclaimer and active model metrics", async () => {
    vi.mocked(predictiveApi.listModels).mockResolvedValue({
      data: { count: 1, next: null, previous: null, results: [{ id: "m1", name: "XGB", version: "v1.0.0", algorithm: "xgboost", task_type: "failure_prediction", accuracy: 0.91, precision: 0.89, recall: 0.88, f1_score: 0.885, roc_auc: 0.94, rmse: 85.2, training_samples: 415, is_active: true, created_at: "" }] },
    } as never);
    vi.mocked(predictiveApi.listResults).mockResolvedValue({ data: { count: 0, next: null, previous: null, results: [] } } as never);

    renderWithProviders(<AuthProvider><PredictiveMaintenancePage /></AuthProvider>);
    expect(screen.getByText(/Model Disclaimer:/)).toBeInTheDocument();
    await waitFor(() => expect(screen.getByText("v1.0.0")).toBeInTheDocument());
  });
});
