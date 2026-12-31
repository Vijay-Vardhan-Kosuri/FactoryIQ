import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Cpu, Play, RefreshCw } from "lucide-react";
import { predictiveApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { LoadingSpinner, PageHeader, StatCard, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { formatDateTime } from "../../utils/formatters";

export const PredictiveMaintenancePage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [algorithm, setAlgorithm] = useState<"xgboost" | "random_forest">("xgboost");

  const { data: models } = useQuery({
    queryKey: ["ml-models"],
    queryFn: async () => (await predictiveApi.listModels()).data,
  });

  const { data: results, isLoading } = useQuery({
    queryKey: ["predictive-results"],
    queryFn: async () => (await predictiveApi.listResults()).data,
  });

  const trainMutation = useMutation({
    mutationFn: () => predictiveApi.train(algorithm),
    onSuccess: (res) => {
      showToast("success", `Trained ${res.data.version} (${res.data.algorithm})`, `Accuracy: ${(res.data.accuracy * 100).toFixed(1)}%`);
      void queryClient.invalidateQueries({ queryKey: ["ml-models"] });
    },
    onError: (err) => showToast("error", "Training failed", getApiErrorMessage(err)),
  });

  const predictMutation = useMutation({
    mutationFn: () => predictiveApi.predict(),
    onSuccess: () => {
      showToast("success", "Fleet predictive maintenance completed");
      void queryClient.invalidateQueries({ queryKey: ["predictive-results"] });
    },
    onError: (err) => showToast("error", "Prediction failed", getApiErrorMessage(err)),
  });

  const activeModel = models?.results.find((m) => m.is_active) || models?.results[0];

  return (
    <div>
      <PageHeader
        title="Predictive Maintenance (ML)"
        subtitle="Probabilistic equipment failure classification, RUL estimation, and maintenance recommendations."
        actions={
          <>
            {hasPermission("predictive.train") && (
              <>
                <select
                  aria-label="Select ML algorithm"
                  value={algorithm}
                  onChange={(e) => setAlgorithm(e.target.value as typeof algorithm)}
                  className="px-3 py-1.5 text-xs bg-white border border-slate-300 rounded-md"
                >
                  <option value="xgboost">XGBoost Classifier</option>
                  <option value="random_forest">Random Forest</option>
                </select>
                <button
                  type="button"
                  onClick={() => trainMutation.mutate()}
                  disabled={trainMutation.isPending}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-800 text-white rounded-md hover:bg-slate-900"
                >
                  <RefreshCw className="h-3.5 w-3.5" /> {trainMutation.isPending ? "Training..." : "Train Model"}
                </button>
              </>
            )}
            <button
              type="button"
              onClick={() => predictMutation.mutate()}
              disabled={predictMutation.isPending}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Play className="h-3.5 w-3.5" /> {predictMutation.isPending ? "Scoring..." : "Run Fleet Predictions"}
            </button>
          </>
        }
      />

      <div className="mb-5 rounded-md border border-amber-200 bg-amber-50 px-4 py-2.5 text-xs text-amber-800">
        <strong>Model Disclaimer:</strong> Predictions represent probabilistic ML risk estimates generated from historical and simulated telemetry trends, not guaranteed equipment failures.
      </div>

      {activeModel && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
          <StatCard label="Active Model" value={activeModel.version} sublabel={activeModel.algorithm.toUpperCase()} icon={<Cpu className="h-4 w-4" />} />
          <StatCard label="Accuracy" value={`${(activeModel.accuracy * 100).toFixed(1)}%`} />
          <StatCard label="F1 Score" value={`${(activeModel.f1_score * 100).toFixed(1)}%`} />
          <StatCard label="ROC-AUC" value={activeModel.roc_auc.toFixed(3)} />
          <StatCard label="RUL RMSE" value={`${activeModel.rmse ?? "—"} h`} sublabel={`${activeModel.training_samples} samples`} />
        </div>
      )}

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Machine</th>
                <th className="px-4 py-3">Health Score</th>
                <th className="px-4 py-3">Failure Prob</th>
                <th className="px-4 py-3">Risk</th>
                <th className="px-4 py-3">Est. RUL</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Recommendation</th>
                <th className="px-4 py-3">Scored At</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {results?.results.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <div className="font-semibold text-slate-900">{r.machine_code}</div>
                    <div className="text-slate-500">{r.factory_name}</div>
                  </td>
                  <td className="px-4 py-3 font-semibold">{r.health_score}/100</td>
                  <td className="px-4 py-3 font-semibold">{r.failure_probability}%</td>
                  <td className="px-4 py-3"><StatusBadge status={r.risk_level} /></td>
                  <td className="px-4 py-3">{r.estimated_rul_hours ?? "—"} h</td>
                  <td className="px-4 py-3"><StatusBadge status={r.recommended_priority} /></td>
                  <td className="px-4 py-3 max-w-xs text-slate-600">{r.recommendation_text}</td>
                  <td className="px-4 py-3 text-slate-500">{formatDateTime(r.predicted_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
