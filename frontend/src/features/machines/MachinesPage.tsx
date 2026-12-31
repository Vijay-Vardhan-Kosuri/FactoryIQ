import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus } from "lucide-react";
import { factoriesApi, machinesApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { SimpleBarChart } from "../../components/charts/AnalyticsCharts";
import { LoadingSpinner, Modal, PageHeader, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { machineSchema } from "../../schemas";

type MachineForm = z.infer<typeof machineSchema>;

export const MachinesPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);

  const { data: machinesData, isLoading } = useQuery({
    queryKey: ["machines-list"],
    queryFn: async () => (await machinesApi.list()).data,
  });

  const { data: oeeList } = useQuery({
    queryKey: ["machines-oee-fleet"],
    queryFn: async () => (await machinesApi.analytics()).data,
  });

  const { data: factoriesData } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const form = useForm<MachineForm>({
    resolver: zodResolver(machineSchema),
    defaultValues: { category: "cnc_mill", rated_capacity_per_hour: 60, installation_date: "2025-01-15" },
  });

  const createMutation = useMutation({
    mutationFn: (d: MachineForm) => machinesApi.create(d),
    onSuccess: () => {
      showToast("success", "Machine registered");
      setModalOpen(false);
      form.reset();
      void queryClient.invalidateQueries({ queryKey: ["machines-list"] });
      void queryClient.invalidateQueries({ queryKey: ["machines-oee-fleet"] });
    },
    onError: (err) => showToast("error", "Registration failed", getApiErrorMessage(err)),
  });

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) => machinesApi.updateStatus(id, status),
    onSuccess: () => {
      showToast("success", "Machine status updated");
      void queryClient.invalidateQueries({ queryKey: ["machines-list"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Machine Performance & OEE Analytics"
        subtitle="Monitor machine health, OEE components (Availability, Performance, Quality), and energy."
        actions={
          hasPermission("machines.manage") && (
            <button
              type="button"
              onClick={() => setModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              <Plus className="h-3.5 w-3.5" /> Register Machine
            </button>
          )
        }
      />

      {oeeList && oeeList.length > 0 && (
        <div className="bg-white rounded-lg border border-slate-200 p-5 mb-6">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Fleet OEE & Utilization Comparison (%)</h2>
          <SimpleBarChart
            data={oeeList.slice(0, 10) as unknown as Array<Record<string, unknown>>}
            xKey="machine_code"
            bars={[
              { key: "oee_pct", name: "OEE %", color: "#2563eb" },
              { key: "availability_pct", name: "Availability %", color: "#0f766e" },
              { key: "utilization_pct", name: "Utilization %", color: "#d97706" },
            ]}
          />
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
                <th className="px-4 py-3">Factory / Line</th>
                <th className="px-4 py-3">Temp</th>
                <th className="px-4 py-3">Vibration</th>
                <th className="px-4 py-3">Pressure</th>
                <th className="px-4 py-3">Hours</th>
                <th className="px-4 py-3">Energy</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Control</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {machinesData?.results.map((m) => (
                <tr key={m.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <div className="font-semibold text-slate-900">{m.machine_code}</div>
                    <div className="text-slate-500">{m.name}</div>
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    <div>{m.factory_name}</div>
                    <div className="text-slate-400">{m.line_name || "—"}</div>
                  </td>
                  <td className="px-4 py-3">{m.temperature} °C</td>
                  <td className="px-4 py-3">{m.vibration} mm/s</td>
                  <td className="px-4 py-3">{m.pressure} bar</td>
                  <td className="px-4 py-3">{m.operating_hours} h</td>
                  <td className="px-4 py-3">{m.energy_consumption_kwh} kWh</td>
                  <td className="px-4 py-3"><StatusBadge status={m.status} /></td>
                  <td className="px-4 py-3">
                    {hasPermission("machines.manage") && (
                      <select
                        aria-label={`Status for ${m.machine_code}`}
                        value={m.status}
                        onChange={(e) => statusMutation.mutate({ id: m.id, status: e.target.value })}
                        className="px-2 py-1 border border-slate-300 rounded text-xs bg-white"
                      >
                        <option value="running">Running</option>
                        <option value="idle">Idle</option>
                        <option value="under_maintenance">Under Maintenance</option>
                        <option value="breakdown">Breakdown</option>
                        <option value="offline">Offline</option>
                      </select>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Register Industrial Machine">
        <form onSubmit={form.handleSubmit((d) => createMutation.mutate(d))} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Machine Code</label>
              <input {...form.register("machine_code")} placeholder="MCH-201" className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Name</label>
              <input {...form.register("name")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Category</label>
              <select {...form.register("category")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="cnc_mill">CNC Milling Center</option>
                <option value="robotic_arm">Robotic Welding Arm</option>
                <option value="stamping_press">Hydraulic Stamping Press</option>
                <option value="injection_molder">Injection Molding Machine</option>
                <option value="assembly_station">Automated Assembly Station</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Manufacturer</label>
              <input {...form.register("manufacturer")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Factory</label>
              <select {...form.register("factory")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Factory</option>
                {factoriesData?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Installation Date</label>
              <input type="date" {...form.register("installation_date")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <button type="submit" className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Register Machine
          </button>
        </form>
      </Modal>
    </div>
  );
};
