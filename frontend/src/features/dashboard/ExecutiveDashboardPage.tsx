import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  AlertTriangle,
  Cpu,
  DollarSign,
  Download,
  Factory as FactoryIcon,
  Gauge,
  ShieldCheck,
  Wrench,
} from "lucide-react";
import { factoriesApi, reportingApi } from "../../api/services";
import { SimpleBarChart } from "../../components/charts/AnalyticsCharts";
import { ErrorBanner, LoadingSpinner, PageHeader, StatCard, StatusBadge } from "../../components/common";
import { useToast } from "../../context/ToastContext";
import { downloadBlob, formatCurrency, formatDateTime, formatNumber } from "../../utils/formatters";

export const ExecutiveDashboardPage: React.FC = () => {
  const { showToast } = useToast();
  const [period, setPeriod] = useState<"daily" | "weekly" | "monthly" | "yearly">("monthly");
  const [factoryId, setFactoryId] = useState<string>("");
  const [lineId, setLineId] = useState<string>("");

  const { data: factoriesData } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: linesData } = useQuery({
    queryKey: ["lines-list", factoryId],
    queryFn: async () => (await factoriesApi.listLines(factoryId ? { factory: factoryId } : undefined)).data,
  });

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["executive-dashboard", period, factoryId, lineId],
    queryFn: async () =>
      (await reportingApi.dashboard({ period, factory: factoryId || undefined, line: lineId || undefined })).data,
  });

  const handleExport = async (fmt: "csv" | "xlsx" | "pdf") => {
    try {
      const res = await reportingApi.exportFile("production_performance", fmt, factoryId || undefined);
      downloadBlob(res.data as Blob, `executive-summary.${fmt}`);
      showToast("success", `Exported ${fmt.toUpperCase()} report`);
    } catch {
      showToast("error", "Export failed");
    }
  };

  return (
    <div>
      <PageHeader
        title="Executive Operations Dashboard"
        subtitle="Centralized manufacturing KPIs, OEE, quality, costs, and predictive alerts."
        actions={
          <>
            <select
              aria-label="Filter by time period"
              value={period}
              onChange={(e) => setPeriod(e.target.value as typeof period)}
              className="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md"
            >
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
              <option value="yearly">Yearly</option>
            </select>
            <select
              aria-label="Filter by factory"
              value={factoryId}
              onChange={(e) => {
                setFactoryId(e.target.value);
                setLineId("");
              }}
              className="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md"
            >
              <option value="">All Factories</option>
              {factoriesData?.results.map((f) => (
                <option key={f.id} value={f.id}>
                  {f.name}
                </option>
              ))}
            </select>
            <select
              aria-label="Filter by production line"
              value={lineId}
              onChange={(e) => setLineId(e.target.value)}
              className="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md"
            >
              <option value="">All Lines</option>
              {linesData?.results.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.name}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => handleExport("csv")}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" /> CSV
            </button>
            <button
              type="button"
              onClick={() => handleExport("pdf")}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Download className="h-3.5 w-3.5" /> PDF
            </button>
          </>
        }
      />

      {isLoading && <LoadingSpinner />}
      {error && <ErrorBanner message="Failed to load executive dashboard." onRetry={() => void refetch()} />}

      {data && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-4 xl:grid-cols-5 gap-4">
            <StatCard label="Total Factories" value={data.kpis.total_factories} sublabel={`${data.kpis.active_production_lines} active lines`} icon={<FactoryIcon className="h-4 w-4" />} />
            <StatCard label="Machines" value={`${data.kpis.operational_machines}/${data.kpis.total_machines}`} sublabel={`${data.kpis.machines_under_maintenance} under maintenance`} icon={<Cpu className="h-4 w-4" />} />
            <StatCard label="Output Today" value={formatNumber(data.kpis.production_output_today)} sublabel={`${data.kpis.target_achievement_pct}% target achievement`} icon={<Activity className="h-4 w-4" />} />
            <StatCard label="OEE Score" value={`${data.kpis.oee_pct}%`} sublabel={`Utilization: ${data.kpis.machine_utilization_pct}%`} icon={<Gauge className="h-4 w-4" />} />
            <StatCard label="Defect Rate" value={`${data.kpis.defect_rate_pct}%`} sublabel={`Downtime: ${data.kpis.total_downtime_hours}h`} icon={<ShieldCheck className="h-4 w-4" />} />
            <StatCard label="Production Cost" value={formatCurrency(data.kpis.production_cost)} sublabel={`Maint: ${formatCurrency(data.kpis.maintenance_expenses)}`} icon={<DollarSign className="h-4 w-4" />} />
            <StatCard label="Critical Alerts" value={data.kpis.critical_alerts_count} sublabel={`${data.kpis.unread_notifications} unread notifications`} icon={<AlertTriangle className="h-4 w-4" />} />
            <StatCard label="Period Output" value={formatNumber(data.kpis.total_produced_period)} sublabel={`Period: ${period}`} icon={<Wrench className="h-4 w-4" />} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-white rounded-lg border border-slate-200 p-5">
              <h2 className="text-sm font-semibold text-slate-900 mb-4">Production Output vs Defects by Factory</h2>
              {data.production_by_factory.length > 0 ? (
                <SimpleBarChart
                  data={data.production_by_factory}
                  xKey="factory"
                  bars={[
                    { key: "produced", name: "Produced Units", color: "#2563eb" },
                    { key: "defective", name: "Defective Units", color: "#dc2626" },
                  ]}
                />
              ) : (
                <p className="text-xs text-slate-500 py-10 text-center">No production records in selected period.</p>
              )}
            </div>

            <div className="bg-white rounded-lg border border-slate-200 p-5">
              <h2 className="text-sm font-semibold text-slate-900 mb-3">Critical Machine Alerts (ML Estimate)</h2>
              <div className="space-y-3 max-h-[280px] overflow-y-auto">
                {data.critical_alerts.length > 0 ? (
                  data.critical_alerts.map((alert) => (
                    <div key={alert.id} className="p-3 rounded border border-slate-200 bg-slate-50">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">{alert.machine_code}</span>
                        <StatusBadge status={alert.risk_level} />
                      </div>
                      <p className="text-xs text-slate-600 mt-1">{alert.recommendation}</p>
                      <div className="text-[11px] text-slate-400 mt-1">
                        Est. Failure Prob: {alert.failure_probability}%
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-xs text-slate-500 py-6 text-center">No high/critical alerts.</p>
                )}
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Recent Operational Activities</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-200 text-slate-500 uppercase">
                  <tr>
                    <th className="py-2 pr-4">Action</th>
                    <th className="py-2 pr-4">Module</th>
                    <th className="py-2 pr-4">Actor</th>
                    <th className="py-2">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.recent_activities.map((act) => (
                    <tr key={act.id}>
                      <td className="py-2 pr-4 font-medium text-slate-900">{act.action}</td>
                      <td className="py-2 pr-4 text-slate-600">{act.module}</td>
                      <td className="py-2 pr-4 text-slate-600">{act.actor}</td>
                      <td className="py-2 text-slate-500">{formatDateTime(act.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
