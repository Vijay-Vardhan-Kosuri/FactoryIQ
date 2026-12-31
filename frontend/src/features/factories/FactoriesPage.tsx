import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus, Trash2 } from "lucide-react";
import { factoriesApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { ConfirmDialog, LoadingSpinner, Modal, PageHeader, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { factorySchema } from "../../schemas";

type FactoryForm = z.infer<typeof factorySchema>;

export const FactoriesPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<"factories" | "lines" | "operators">("factories");
  const [modalOpen, setModalOpen] = useState(false);
  const [deleteId, setDeleteId] = useState<string | null>(null);

  const { data: factories, isLoading } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: lines } = useQuery({
    queryKey: ["lines-list-all"],
    queryFn: async () => (await factoriesApi.listLines()).data,
  });

  const { data: operators } = useQuery({
    queryKey: ["operators-list"],
    queryFn: async () => (await factoriesApi.listOperators()).data,
  });

  const form = useForm<FactoryForm>({
    resolver: zodResolver(factorySchema),
    defaultValues: { country: "United States", industry_type: "Automotive", capacity_units_per_day: 1500 },
  });

  const createMutation = useMutation({
    mutationFn: (d: FactoryForm) => factoriesApi.create(d),
    onSuccess: () => {
      showToast("success", "Factory created");
      setModalOpen(false);
      form.reset();
      void queryClient.invalidateQueries({ queryKey: ["factories-list"] });
    },
    onError: (err) => showToast("error", "Create failed", getApiErrorMessage(err)),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => factoriesApi.delete(id),
    onSuccess: () => {
      showToast("success", "Factory archived");
      setDeleteId(null);
      void queryClient.invalidateQueries({ queryKey: ["factories-list"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Factories, Lines & Operators"
        subtitle="Manage industrial plants, production lines, and assigned shift operators."
        actions={
          hasPermission("factories.manage") && (
            <button
              type="button"
              onClick={() => setModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> Add Factory
            </button>
          )
        }
      />

      <div className="flex gap-2 mb-4">
        {(["factories", "lines", "operators"] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`px-3.5 py-1.5 text-xs font-semibold rounded-md capitalize ${
              tab === t ? "bg-slate-900 text-white" : "bg-white border border-slate-200 text-slate-700"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : (
        <div className="bg-white rounded-lg border border-slate-200 overflow-x-auto">
          {tab === "factories" && (
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                <tr>
                  <th className="px-4 py-3">Code</th>
                  <th className="px-4 py-3">Name</th>
                  <th className="px-4 py-3">Location</th>
                  <th className="px-4 py-3">Industry</th>
                  <th className="px-4 py-3">Capacity/Day</th>
                  <th className="px-4 py-3">Lines / Machines</th>
                  <th className="px-4 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {factories?.results.map((f) => (
                  <tr key={f.id}>
                    <td className="px-4 py-3 font-semibold text-slate-900">{f.code}</td>
                    <td className="px-4 py-3 font-medium">{f.name}</td>
                    <td className="px-4 py-3 text-slate-600">{f.location}, {f.country}</td>
                    <td className="px-4 py-3 text-slate-600">{f.industry_type}</td>
                    <td className="px-4 py-3">{f.capacity_units_per_day}</td>
                    <td className="px-4 py-3">{f.line_count} / {f.machine_count}</td>
                    <td className="px-4 py-3">
                      {hasPermission("factories.manage") && (
                        <button
                          type="button"
                          onClick={() => setDeleteId(f.id)}
                          className="text-rose-600 hover:text-rose-800"
                          aria-label={`Delete ${f.name}`}
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "lines" && (
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                <tr>
                  <th className="px-4 py-3">Code</th>
                  <th className="px-4 py-3">Line Name</th>
                  <th className="px-4 py-3">Factory</th>
                  <th className="px-4 py-3">Target/Hr</th>
                  <th className="px-4 py-3">Machines</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {lines?.results.map((l) => (
                  <tr key={l.id}>
                    <td className="px-4 py-3 font-semibold">{l.code}</td>
                    <td className="px-4 py-3">{l.name}</td>
                    <td className="px-4 py-3 text-slate-600">{l.factory_name}</td>
                    <td className="px-4 py-3">{l.target_units_per_hour}</td>
                    <td className="px-4 py-3">{l.machine_count}</td>
                    <td className="px-4 py-3"><StatusBadge status={l.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "operators" && (
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                <tr>
                  <th className="px-4 py-3">Employee ID</th>
                  <th className="px-4 py-3">Full Name</th>
                  <th className="px-4 py-3">Factory</th>
                  <th className="px-4 py-3">Line</th>
                  <th className="px-4 py-3">Shift</th>
                  <th className="px-4 py-3">Skill Level</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {operators?.results.map((op) => (
                  <tr key={op.id}>
                    <td className="px-4 py-3 font-semibold">{op.employee_code}</td>
                    <td className="px-4 py-3">{op.full_name}</td>
                    <td className="px-4 py-3">{op.factory_name}</td>
                    <td className="px-4 py-3">{op.line_name || "—"}</td>
                    <td className="px-4 py-3">{op.shift_name || "—"}</td>
                    <td className="px-4 py-3 capitalize">{op.skill_level}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add New Factory">
        <form onSubmit={form.handleSubmit((d) => createMutation.mutate(d))} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Code</label>
              <input {...form.register("code")} placeholder="FAC-04" className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Name</label>
              <input {...form.register("name")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Location</label>
              <input {...form.register("location")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Country</label>
              <input {...form.register("country")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Industry Type</label>
              <input {...form.register("industry_type")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Capacity / Day</label>
              <input type="number" {...form.register("capacity_units_per_day")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <button type="submit" className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Create Factory
          </button>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(deleteId)}
        title="Archive Factory"
        message="Are you sure you want to archive this factory? Historical records will be preserved."
        confirmLabel="Archive"
        onConfirm={() => deleteId && deleteMutation.mutate(deleteId)}
        onCancel={() => setDeleteId(null)}
      />
    </div>
  );
};
