import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { costsApi, factoriesApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { SimpleBarChart, SimplePieChart } from "../../components/charts/AnalyticsCharts";
import { LoadingSpinner, Modal, PageHeader, StatCard } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { formatCurrency, formatNumber } from "../../utils/formatters";

export const CostAnalysisPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [factory, setFactory] = useState("");
  const [rawMat, setRawMat] = useState("15000");
  const [labor, setLabor] = useState("8000");
  const [elec, setElec] = useState("3200");
  const [est, setEst] = useState("27000");
  const [units, setUnits] = useState("900");

  const { data: summary } = useQuery({
    queryKey: ["cost-summary"],
    queryFn: async () => (await costsApi.summary()).data,
  });

  const { data: records, isLoading } = useQuery({
    queryKey: ["cost-records"],
    queryFn: async () => (await costsApi.listRecords()).data,
  });

  const { data: factories } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      costsApi.createRecord({
        factory,
        period_date: new Date().toISOString().slice(0, 10),
        raw_material_cost: rawMat,
        labor_cost: labor,
        electricity_cost: elec,
        machine_operating_cost: "2500",
        maintenance_cost: "1200",
        overhead_cost: "1800",
        estimated_total_cost: est,
        units_produced: parseInt(units, 10),
      }),
    onSuccess: () => {
      showToast("success", "Cost record added");
      setModalOpen(false);
      void queryClient.invalidateQueries({ queryKey: ["cost-records"] });
      void queryClient.invalidateQueries({ queryKey: ["cost-summary"] });
    },
    onError: (err) => showToast("error", "Failed to save cost", getApiErrorMessage(err)),
  });

  const pieData = summary
    ? [
        { name: "Raw Material", value: summary.breakdown.raw_material },
        { name: "Labor", value: summary.breakdown.labor },
        { name: "Electricity", value: summary.breakdown.electricity },
        { name: "Operating", value: summary.breakdown.machine_operating },
        { name: "Maintenance", value: summary.breakdown.maintenance },
        { name: "Overhead", value: summary.breakdown.overhead },
      ]
    : [];

  return (
    <div>
      <PageHeader
        title="Production Cost Analysis"
        subtitle="Track material, labor, energy, maintenance expenses, and actual vs estimated variance."
        actions={
          hasPermission("costs.manage") && (
            <button
              type="button"
              onClick={() => setModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> Record Cost
            </button>
          )
        }
      />

      {summary && (
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          <StatCard label="Actual Total Cost" value={formatCurrency(summary.total_actual_cost)} />
          <StatCard label="Estimated Cost" value={formatCurrency(summary.total_estimated_cost)} />
          <StatCard label="Cost Variance" value={formatCurrency(summary.cost_variance)} />
          <StatCard label="Avg Cost / Unit" value={formatCurrency(summary.avg_cost_per_unit)} />
          <StatCard label="Energy Consumed" value={`${formatNumber(summary.total_kwh)} kWh`} />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Actual vs Estimated Cost by Factory</h2>
          <SimpleBarChart
            data={summary?.by_factory || []}
            xKey="factory"
            bars={[
              { key: "actual", name: "Actual Cost ($)", color: "#2563eb" },
              { key: "estimated", name: "Estimated ($)", color: "#64748b" },
            ]}
          />
        </div>
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Expense Distribution</h2>
          <SimplePieChart data={pieData} />
        </div>
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Factory</th>
                <th className="px-4 py-3">Units</th>
                <th className="px-4 py-3">Actual Total</th>
                <th className="px-4 py-3">Estimated</th>
                <th className="px-4 py-3">Cost/Unit</th>
                <th className="px-4 py-3">Variance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {records?.results.map((r) => (
                <tr key={r.id}>
                  <td className="px-4 py-3">{r.period_date}</td>
                  <td className="px-4 py-3 font-medium">{r.factory_name}</td>
                  <td className="px-4 py-3">{r.units_produced}</td>
                  <td className="px-4 py-3 font-semibold">{formatCurrency(r.actual_total_cost)}</td>
                  <td className="px-4 py-3">{formatCurrency(r.estimated_total_cost)}</td>
                  <td className="px-4 py-3">{formatCurrency(r.cost_per_unit)}</td>
                  <td className={`px-4 py-3 font-semibold ${r.cost_variance > 0 ? "text-rose-600" : "text-emerald-600"}`}>
                    {formatCurrency(r.cost_variance)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Record Production Cost">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Factory</label>
            <select value={factory} onChange={(e) => setFactory(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Select Factory</option>
              {factories?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Raw Material ($)</label>
              <input type="number" value={rawMat} onChange={(e) => setRawMat(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Labor ($)</label>
              <input type="number" value={labor} onChange={(e) => setLabor(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Electricity ($)</label>
              <input type="number" value={elec} onChange={(e) => setElec(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Estimated Total ($)</label>
              <input type="number" value={est} onChange={(e) => setEst(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Units Produced</label>
            <input type="number" value={units} onChange={(e) => setUnits(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <button type="button" onClick={() => createMutation.mutate()} className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Save Cost Record
          </button>
        </div>
      </Modal>
    </div>
  );
};
