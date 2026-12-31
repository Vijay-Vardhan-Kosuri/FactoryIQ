import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Plus } from "lucide-react";
import { downtimeApi, machinesApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { SimpleBarChart } from "../../components/charts/AnalyticsCharts";
import { LoadingSpinner, Modal, PageHeader, StatCard, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { formatCurrency, formatDateTime } from "../../utils/formatters";

export const DowntimeAnalysisPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [machineId, setMachineId] = useState("");
  const [dtype, setDtype] = useState("unplanned");
  const [cause, setCause] = useState("mechanical");
  const [duration, setDuration] = useState("45");
  const [notes, setNotes] = useState("");

  const { data: summary } = useQuery({
    queryKey: ["downtime-summary"],
    queryFn: async () => (await downtimeApi.summary()).data,
  });

  const { data: records, isLoading } = useQuery({
    queryKey: ["downtime-records"],
    queryFn: async () => (await downtimeApi.listRecords()).data,
  });

  const { data: predictions } = useQuery({
    queryKey: ["downtime-predictions"],
    queryFn: async () => (await downtimeApi.listPredictions()).data,
  });

  const { data: machines } = useQuery({
    queryKey: ["machines-list"],
    queryFn: async () => (await machinesApi.list()).data,
  });

  const predictMutation = useMutation({
    mutationFn: () => downtimeApi.runPredictions(),
    onSuccess: () => {
      showToast("success", "Downtime risk predictions updated");
      void queryClient.invalidateQueries({ queryKey: ["downtime-predictions"] });
    },
  });

  const createMutation = useMutation({
    mutationFn: () => {
      const m = machines?.results.find((x) => x.id === machineId);
      const start = new Date();
      const end = new Date(start.getTime() + parseInt(duration, 10) * 60000);
      return downtimeApi.createRecord({
        factory: m?.factory,
        machine: machineId,
        downtime_type: dtype,
        root_cause_category: cause,
        start_time: start.toISOString(),
        end_time: end.toISOString(),
        estimated_cost: "950.00",
        root_cause_notes: notes,
      });
    },
    onSuccess: () => {
      showToast("success", "Downtime incident logged");
      setModalOpen(false);
      void queryClient.invalidateQueries({ queryKey: ["downtime-records"] });
      void queryClient.invalidateQueries({ queryKey: ["downtime-summary"] });
    },
    onError: (err) => showToast("error", "Log failed", getApiErrorMessage(err)),
  });

  return (
    <div>
      <PageHeader
        title="Downtime Prediction & Root Cause Analysis"
        subtitle="Track planned/unplanned stoppages, financial impact, and ML downtime risk estimates."
        actions={
          hasPermission("downtime.manage") && (
            <>
              <button
                type="button"
                onClick={() => predictMutation.mutate()}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-800 text-white rounded-md hover:bg-slate-900"
              >
                <Play className="h-3.5 w-3.5" /> Run Downtime Risk ML
              </button>
              <button
                type="button"
                onClick={() => setModalOpen(true)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                <Plus className="h-3.5 w-3.5" /> Log Downtime
              </button>
            </>
          )
        }
      />

      {summary && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
          <StatCard label="Total Downtime" value={`${summary.total_downtime_hours} hrs`} />
          <StatCard label="Estimated Cost Impact" value={formatCurrency(summary.total_estimated_cost)} />
          <StatCard label="Total Incidents" value={summary.incident_count} />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Downtime Minutes by Root Cause</h2>
          <SimpleBarChart
            data={summary?.by_root_cause || []}
            xKey="root_cause_category"
            bars={[{ key: "minutes", name: "Minutes", color: "#d97706" }]}
          />
        </div>
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">ML Downtime Risk Predictions</h2>
          <div className="max-h-[280px] overflow-y-auto divide-y divide-slate-100 text-xs">
            {predictions?.results.slice(0, 8).map((p) => (
              <div key={p.id} className="py-2.5 flex items-center justify-between gap-3">
                <div>
                  <div className="font-semibold text-slate-900">{p.machine_code} — {p.primary_risk_factor}</div>
                  <div className="text-slate-500">{p.recommended_action}</div>
                </div>
                <div className="text-right shrink-0">
                  <div className="font-bold">{p.downtime_probability}%</div>
                  <StatusBadge status={p.risk_level} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Machine</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Root Cause</th>
                <th className="px-4 py-3">Duration</th>
                <th className="px-4 py-3">Est. Cost</th>
                <th className="px-4 py-3">Start Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {records?.results.map((r) => (
                <tr key={r.id}>
                  <td className="px-4 py-3 font-semibold">{r.machine_code}</td>
                  <td className="px-4 py-3"><StatusBadge status={r.downtime_type} /></td>
                  <td className="px-4 py-3 capitalize">{r.root_cause_category.replace(/_/g, " ")}</td>
                  <td className="px-4 py-3">{r.duration_minutes} min</td>
                  <td className="px-4 py-3">{formatCurrency(r.estimated_cost)}</td>
                  <td className="px-4 py-3 text-slate-500">{formatDateTime(r.start_time)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Log Downtime Incident">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Machine</label>
            <select value={machineId} onChange={(e) => setMachineId(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Select Machine</option>
              {machines?.results.map((m) => <option key={m.id} value={m.id}>{m.machine_code} - {m.name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Type</label>
              <select value={dtype} onChange={(e) => setDtype(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="unplanned">Unplanned</option>
                <option value="planned">Planned</option>
                <option value="breakdown">Breakdown</option>
                <option value="maintenance">Maintenance</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Root Cause</label>
              <select value={cause} onChange={(e) => setCause(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="mechanical">Mechanical</option>
                <option value="electrical">Electrical</option>
                <option value="thermal">Thermal</option>
                <option value="material_shortage">Material Shortage</option>
                <option value="scheduled_pm">Scheduled PM</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Duration (minutes)</label>
            <input type="number" value={duration} onChange={(e) => setDuration(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Notes</label>
            <textarea value={notes} onChange={(e) => setNotes(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" rows={2} />
          </div>
          <button type="button" onClick={() => createMutation.mutate()} className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Submit Incident
          </button>
        </div>
      </Modal>
    </div>
  );
};
