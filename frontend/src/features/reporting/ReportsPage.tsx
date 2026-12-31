import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { factoriesApi, reportingApi } from "../../api/services";
import { LoadingSpinner, PageHeader } from "../../components/common";
import { useToast } from "../../context/ToastContext";
import { downloadBlob } from "../../utils/formatters";

const REPORT_OPTIONS = [
  { value: "production_performance", label: "Production Performance" },
  { value: "machine_utilization", label: "Machine Utilization & Telemetry" },
  { value: "equipment_failures", label: "Equipment Failures" },
  { value: "predictive_maintenance", label: "Predictive Maintenance" },
  { value: "downtime_analysis", label: "Downtime Analysis" },
  { value: "production_costs", label: "Production Costs" },
  { value: "quality_performance", label: "Quality Performance" },
  { value: "energy_consumption", label: "Energy Consumption" },
  { value: "factory_comparisons", label: "Factory Comparisons" },
];

export const ReportsPage: React.FC = () => {
  const { showToast } = useToast();
  const [reportType, setReportType] = useState("production_performance");
  const [factoryId, setFactoryId] = useState("");

  const { data: factories } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: preview, isLoading } = useQuery({
    queryKey: ["report-preview", reportType, factoryId],
    queryFn: async () => (await reportingApi.preview(reportType, factoryId || undefined)).data,
  });

  const handleExport = async (fmt: "csv" | "xlsx" | "pdf") => {
    try {
      const res = await reportingApi.exportFile(reportType, fmt, factoryId || undefined);
      downloadBlob(res.data as Blob, `${reportType}.${fmt}`);
      showToast("success", `Downloaded ${fmt.toUpperCase()} report`);
    } catch {
      showToast("error", "Export failed");
    }
  };

  return (
    <div>
      <PageHeader
        title="Business Intelligence & Reports"
        subtitle="Generate, preview, and export operational reports in CSV, Excel, and PDF formats."
        actions={
          <>
            <button
              type="button"
              onClick={() => handleExport("csv")}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" /> CSV
            </button>
            <button
              type="button"
              onClick={() => handleExport("xlsx")}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-emerald-600 text-white rounded-md hover:bg-emerald-700"
            >
              <Download className="h-3.5 w-3.5" /> Excel (.xlsx)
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

      <div className="bg-white rounded-lg border border-slate-200 p-4 mb-6 flex flex-wrap gap-4 items-end">
        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Report Dataset</label>
          <select
            aria-label="Select report dataset"
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            className="px-3 py-2 text-xs bg-white border border-slate-300 rounded-md min-w-[240px]"
          >
            {REPORT_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Factory Scope</label>
          <select
            aria-label="Select factory filter"
            value={factoryId}
            onChange={(e) => setFactoryId(e.target.value)}
            className="px-3 py-2 text-xs bg-white border border-slate-300 rounded-md min-w-[220px]"
          >
            <option value="">All Accessible Factories</option>
            {factories?.results.map((f) => (
              <option key={f.id} value={f.id}>{f.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                {preview?.headers?.map((h: string) => (
                  <th key={h} className="px-4 py-3">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {preview?.rows?.map((row: (string | number)[], idx: number) => (
                <tr key={idx}>
                  {row.map((cell, cIdx) => (
                    <td key={cIdx} className="px-4 py-2.5 text-slate-700">{String(cell)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
