import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Plus, X } from "lucide-react";
import { factoriesApi, qualityApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { SimpleBarChart, SimplePieChart } from "../../components/charts/AnalyticsCharts";
import { LoadingSpinner, Modal, PageHeader, StatCard, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { formatNumber } from "../../utils/formatters";

export const QualityAnalysisPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [code, setCode] = useState("INSP-2026-901");
  const [productId, setProductId] = useState("");
  const [factoryId, setFactoryId] = useState("");
  const [inspected, setInspected] = useState("200");
  const [accepted, setAccepted] = useState("194");
  const [rejected, setRejected] = useState("6");

  const { data: summary } = useQuery({
    queryKey: ["quality-summary"],
    queryFn: async () => (await qualityApi.summary()).data,
  });

  const { data: inspections, isLoading } = useQuery({
    queryKey: ["quality-inspections"],
    queryFn: async () => (await qualityApi.listInspections()).data,
  });

  const { data: products } = useQuery({
    queryKey: ["quality-products"],
    queryFn: async () => (await qualityApi.listProducts()).data,
  });

  const { data: factories } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      qualityApi.createInspection({
        inspection_code: code,
        product: productId,
        factory: factoryId,
        inspected_units: parseInt(inspected, 10),
        accepted_units: parseInt(accepted, 10),
        rejected_units: parseInt(rejected, 10),
        rework_units: 2,
      }),
    onSuccess: () => {
      showToast("success", "Inspection recorded");
      setModalOpen(false);
      void queryClient.invalidateQueries({ queryKey: ["quality-inspections"] });
      void queryClient.invalidateQueries({ queryKey: ["quality-summary"] });
    },
    onError: (err) => showToast("error", "Create failed", getApiErrorMessage(err)),
  });

  const approveMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) => qualityApi.approveInspection(id, status),
    onSuccess: () => {
      showToast("success", "Inspection status updated");
      void queryClient.invalidateQueries({ queryKey: ["quality-inspections"] });
    },
  });

  const defectPie =
    summary?.defect_distribution?.map((d: { category: string; count: number }) => ({
      name: d.category,
      value: d.count,
    })) || [];

  return (
    <div>
      <PageHeader
        title="Defect & Quality Analysis"
        subtitle="Track product inspections, first-pass yield, defect categories, and approvals."
        actions={
          hasPermission("quality.manage") && (
            <button
              type="button"
              onClick={() => setModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> New Inspection
            </button>
          )
        }
      />

      {summary && (
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          <StatCard label="Total Inspected" value={formatNumber(summary.total_inspected)} />
          <StatCard label="Accepted Units" value={formatNumber(summary.total_accepted)} />
          <StatCard label="Rejected Units" value={formatNumber(summary.total_rejected)} />
          <StatCard label="Defect Rate" value={`${summary.defect_rate_pct}%`} />
          <StatCard label="First-Pass Yield" value={`${summary.first_pass_yield_pct}%`} />
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Defect Distribution by Category</h2>
          <SimplePieChart data={defectPie} />
        </div>
        <div className="bg-white rounded-lg border border-slate-200 p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Factory Quality Comparison (Defect %)</h2>
          <SimpleBarChart
            data={summary?.by_factory || []}
            xKey="factory"
            bars={[{ key: "defect_rate_pct", name: "Defect Rate %", color: "#dc2626" }]}
          />
        </div>
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Code</th>
                <th className="px-4 py-3">Product</th>
                <th className="px-4 py-3">Factory</th>
                <th className="px-4 py-3">Inspected / Acc / Rej</th>
                <th className="px-4 py-3">Defect %</th>
                <th className="px-4 py-3">FPY %</th>
                <th className="px-4 py-3">Approval</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {inspections?.results.map((i) => (
                <tr key={i.id}>
                  <td className="px-4 py-3 font-semibold">{i.inspection_code}</td>
                  <td className="px-4 py-3">{i.product_name}</td>
                  <td className="px-4 py-3">{i.factory_name}</td>
                  <td className="px-4 py-3">{i.inspected_units} / {i.accepted_units} / {i.rejected_units}</td>
                  <td className="px-4 py-3 font-semibold">{i.defect_rate_pct}%</td>
                  <td className="px-4 py-3">{i.first_pass_yield_pct}%</td>
                  <td className="px-4 py-3"><StatusBadge status={i.approval_status} /></td>
                  <td className="px-4 py-3 flex gap-1.5">
                    {hasPermission("quality.manage") && i.approval_status === "pending" && (
                      <>
                        <button
                          type="button"
                          onClick={() => approveMutation.mutate({ id: i.id, status: "approved" })}
                          className="p-1 rounded bg-emerald-50 text-emerald-700 hover:bg-emerald-100"
                          title="Approve"
                        >
                          <Check className="h-3.5 w-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => approveMutation.mutate({ id: i.id, status: "rejected" })}
                          className="p-1 rounded bg-rose-50 text-rose-700 hover:bg-rose-100"
                          title="Reject"
                        >
                          <X className="h-3.5 w-3.5" />
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Record Quality Inspection">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Inspection Code</label>
            <input value={code} onChange={(e) => setCode(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Product</label>
              <select value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Product</option>
                {products?.results?.map((p: { id: string; name: string }) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Factory</label>
              <select value={factoryId} onChange={(e) => setFactoryId(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Factory</option>
                {factories?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Inspected</label>
              <input type="number" value={inspected} onChange={(e) => setInspected(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Accepted</label>
              <input type="number" value={accepted} onChange={(e) => setAccepted(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Rejected</label>
              <input type="number" value={rejected} onChange={(e) => setRejected(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <button type="button" onClick={() => createMutation.mutate()} className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Save Inspection
          </button>
        </div>
      </Modal>
    </div>
  );
};
