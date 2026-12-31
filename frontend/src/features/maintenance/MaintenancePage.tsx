import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { CheckCircle2, Plus } from "lucide-react";
import { factoriesApi, machinesApi, maintenanceApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { LoadingSpinner, Modal, PageHeader, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { workOrderSchema } from "../../schemas";
import { formatCurrency } from "../../utils/formatters";

type WOForm = z.infer<typeof workOrderSchema>;

export const MaintenancePage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"work_orders" | "requests">("work_orders");
  const [modalOpen, setModalOpen] = useState(false);

  const { data: workOrders, isLoading } = useQuery({
    queryKey: ["work-orders"],
    queryFn: async () => (await maintenanceApi.listWorkOrders()).data,
  });

  const { data: requests } = useQuery({
    queryKey: ["maintenance-requests"],
    queryFn: async () => (await maintenanceApi.listRequests()).data,
  });

  const { data: factories } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: machines } = useQuery({
    queryKey: ["machines-list"],
    queryFn: async () => (await machinesApi.list()).data,
  });

  const form = useForm<WOForm>({
    resolver: zodResolver(workOrderSchema),
    defaultValues: { maintenance_type: "preventive", priority: "medium", estimated_cost: 500 },
  });

  const createMutation = useMutation({
    mutationFn: (d: WOForm) => maintenanceApi.createWorkOrder(d),
    onSuccess: () => {
      showToast("success", "Work order created");
      setModalOpen(false);
      form.reset();
      void queryClient.invalidateQueries({ queryKey: ["work-orders"] });
    },
    onError: (err) => showToast("error", "Create failed", getApiErrorMessage(err)),
  });

  const completeMutation = useMutation({
    mutationFn: (id: string) =>
      maintenanceApi.completeWorkOrder(id, {
        completion_notes: "Completed inspection, lubrication, and calibration.",
        duration_hours: 2.0,
      }),
    onSuccess: () => {
      showToast("success", "Work order marked completed");
      void queryClient.invalidateQueries({ queryKey: ["work-orders"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Maintenance Work Order Management"
        subtitle="Manage preventive, corrective, and predictive maintenance work orders and requests."
        actions={
          hasPermission("maintenance.manage") && (
            <button
              type="button"
              onClick={() => setModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> New Work Order
            </button>
          )
        }
      />

      <div className="flex gap-2 mb-4">
        <button
          type="button"
          onClick={() => setTab("work_orders")}
          className={`px-3.5 py-1.5 text-xs font-semibold rounded-md ${
            tab === "work_orders" ? "bg-slate-900 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          Work Orders ({workOrders?.count ?? 0})
        </button>
        <button
          type="button"
          onClick={() => setTab("requests")}
          className={`px-3.5 py-1.5 text-xs font-semibold rounded-md ${
            tab === "requests" ? "bg-slate-900 text-white" : "bg-white border border-slate-200 text-slate-700"
          }`}
        >
          Maintenance Requests ({requests?.count ?? 0})
        </button>
      </div>

      <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : tab === "work_orders" ? (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">WO #</th>
                <th className="px-4 py-3">Title</th>
                <th className="px-4 py-3">Machine</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Est. Cost</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {workOrders?.results.map((wo) => (
                <tr key={wo.id}>
                  <td className="px-4 py-3 font-semibold">{wo.work_order_number}</td>
                  <td className="px-4 py-3 font-medium">{wo.title}</td>
                  <td className="px-4 py-3">{wo.machine_code}</td>
                  <td className="px-4 py-3 capitalize">{wo.maintenance_type}</td>
                  <td className="px-4 py-3"><StatusBadge status={wo.priority} /></td>
                  <td className="px-4 py-3">{formatCurrency(wo.estimated_cost)}</td>
                  <td className="px-4 py-3"><StatusBadge status={wo.status} /></td>
                  <td className="px-4 py-3">
                    {hasPermission("maintenance.manage") && wo.status !== "completed" && (
                      <button
                        type="button"
                        onClick={() => completeMutation.mutate(wo.id)}
                        className="inline-flex items-center gap-1 px-2 py-1 text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 rounded hover:bg-emerald-100"
                      >
                        <CheckCircle2 className="h-3 w-3" /> Complete
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b text-slate-500 uppercase">
              <tr>
                <th className="px-4 py-3">Request #</th>
                <th className="px-4 py-3">Machine</th>
                <th className="px-4 py-3">Title</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {requests?.results.map((req) => (
                <tr key={req.id}>
                  <td className="px-4 py-3 font-semibold">{req.request_code}</td>
                  <td className="px-4 py-3">{req.machine_code}</td>
                  <td className="px-4 py-3">{req.title}</td>
                  <td className="px-4 py-3"><StatusBadge status={req.priority} /></td>
                  <td className="px-4 py-3"><StatusBadge status={req.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Create Maintenance Work Order">
        <form onSubmit={form.handleSubmit((d) => createMutation.mutate(d))} className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Work Order Number</label>
            <input {...form.register("work_order_number")} placeholder="WO-2026-999" className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Factory</label>
              <select {...form.register("factory")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Factory</option>
                {factories?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Machine</label>
              <select {...form.register("machine")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Machine</option>
                {machines?.results.map((m) => <option key={m.id} value={m.id}>{m.machine_code} - {m.name}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Title</label>
            <input {...form.register("title")} className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Type</label>
              <select {...form.register("maintenance_type")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="preventive">Preventive</option>
                <option value="corrective">Corrective</option>
                <option value="predictive">Predictive</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Priority</label>
              <select {...form.register("priority")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Est. Cost ($)</label>
              <input type="number" {...form.register("estimated_cost")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <button type="submit" className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Create Work Order
          </button>
        </form>
      </Modal>
    </div>
  );
};
