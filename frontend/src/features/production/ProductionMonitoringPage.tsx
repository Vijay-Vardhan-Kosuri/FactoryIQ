import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Activity, Plus, Radio } from "lucide-react";
import { factoriesApi, productionApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { SimpleBarChart, SimpleLineChart } from "../../components/charts/AnalyticsCharts";
import { LoadingSpinner, Modal, PageHeader, StatCard, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { useWebSocket } from "../../hooks/useWebSocket";
import { productionOrderSchema, productionOutputSchema } from "../../schemas";
import { formatNumber } from "../../utils/formatters";

type OrderForm = z.infer<typeof productionOrderSchema>;
type OutputForm = z.infer<typeof productionOutputSchema>;

export const ProductionMonitoringPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [orderModalOpen, setOrderModalOpen] = useState(false);
  const [outputModalOpen, setOutputModalOpen] = useState(false);
  const [liveEvents, setLiveEvents] = useState<Array<Record<string, unknown>>>([]);

  const { connected } = useWebSocket("/production/", (msg) => {
    setLiveEvents((prev) => [msg, ...prev].slice(0, 10));
    void queryClient.invalidateQueries({ queryKey: ["production-orders"] });
    void queryClient.invalidateQueries({ queryKey: ["production-summary"] });
  });

  const { data: summary } = useQuery({
    queryKey: ["production-summary"],
    queryFn: async () => (await productionApi.summary()).data,
  });

  const { data: ordersData, isLoading } = useQuery({
    queryKey: ["production-orders"],
    queryFn: async () => (await productionApi.listOrders()).data,
  });

  const { data: factoriesData } = useQuery({
    queryKey: ["factories-list"],
    queryFn: async () => (await factoriesApi.list()).data,
  });

  const { data: linesData } = useQuery({
    queryKey: ["lines-list-all"],
    queryFn: async () => (await factoriesApi.listLines()).data,
  });

  const orderForm = useForm<OrderForm>({
    resolver: zodResolver(productionOrderSchema),
    defaultValues: { priority: "medium" },
  });

  const outputForm = useForm<OutputForm>({
    resolver: zodResolver(productionOutputSchema),
    defaultValues: { quantity_defective: 0, wip_units: 20 },
  });

  const createOrderMutation = useMutation({
    mutationFn: (data: OrderForm) =>
      productionApi.createOrder({
        ...data,
        scheduled_start: new Date().toISOString(),
        scheduled_end: new Date(Date.now() + 86400000 * 2).toISOString(),
      }),
    onSuccess: () => {
      showToast("success", "Production order created");
      setOrderModalOpen(false);
      orderForm.reset();
      void queryClient.invalidateQueries({ queryKey: ["production-orders"] });
    },
    onError: (err) => showToast("error", "Create failed", getApiErrorMessage(err)),
  });

  const recordOutputMutation = useMutation({
    mutationFn: (data: OutputForm) => productionApi.recordOutput(data),
    onSuccess: () => {
      showToast("success", "Production output recorded");
      setOutputModalOpen(false);
      outputForm.reset();
      void queryClient.invalidateQueries({ queryKey: ["production-orders"] });
      void queryClient.invalidateQueries({ queryKey: ["production-summary"] });
    },
    onError: (err) => showToast("error", "Record failed", getApiErrorMessage(err)),
  });

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) => productionApi.updateOrderStatus(id, status),
    onSuccess: () => {
      showToast("success", "Order status updated");
      void queryClient.invalidateQueries({ queryKey: ["production-orders"] });
    },
  });

  return (
    <div>
      <PageHeader
        title="Real-Time Production Monitoring"
        subtitle="Track production orders, targets, shift output, bottlenecks, and live WebSocket telemetry."
        actions={
          <>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-medium bg-slate-100 text-slate-700">
              <Radio className={`h-3.5 w-3.5 ${connected ? "text-emerald-600" : "text-slate-400"}`} />
              {connected ? "WS Live" : "Polling"}
            </span>
            {hasPermission("production.record") && (
              <button
                type="button"
                onClick={() => setOutputModalOpen(true)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-emerald-600 text-white rounded-md hover:bg-emerald-700"
              >
                <Activity className="h-3.5 w-3.5" /> Record Output
              </button>
            )}
            {hasPermission("production.manage") && (
              <button
                type="button"
                onClick={() => setOrderModalOpen(true)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                <Plus className="h-3.5 w-3.5" /> New Order
              </button>
            )}
          </>
        }
      />

      {summary && (
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          <StatCard label="Produced Today" value={formatNumber(summary.produced_today)} sublabel={`Target: ${formatNumber(summary.target_today)}`} />
          <StatCard label="Target Achievement" value={`${summary.target_achievement_pct}%`} />
          <StatCard label="Active Orders" value={summary.active_orders} />
          <StatCard label="WIP Inventory" value={formatNumber(summary.wip_inventory)} />
          <StatCard label="Bottlenecks / Delayed" value={`${summary.bottleneck_orders} / ${summary.delayed_orders}`} />
        </div>
      )}

      {summary && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Hourly Production Output (24h)</h2>
            <SimpleLineChart
              data={summary.hourly_output || []}
              xKey="hour"
              lines={[
                { key: "produced", name: "Produced", color: "#2563eb" },
                { key: "defective", name: "Defective", color: "#dc2626" },
              ]}
            />
          </div>
          <div className="bg-white rounded-lg border border-slate-200 p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Shift-wise Production</h2>
            <SimpleBarChart
              data={summary.shift_wise || []}
              xKey="shift"
              bars={[
                { key: "produced", name: "Produced", color: "#0f766e" },
                { key: "defective", name: "Defective", color: "#d97706" },
              ]}
            />
          </div>
        </div>
      )}

      {liveEvents.length > 0 && (
        <div className="mb-6 bg-slate-900 text-slate-100 rounded-lg p-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-emerald-400 mb-2">Live WebSocket Events</h3>
          <div className="space-y-1 text-xs font-mono">
            {liveEvents.map((ev, idx) => (
              <div key={idx}>
                [{String(ev.event)}] Order {String(ev.order_number)} → Status: {String(ev.status)}
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="bg-white rounded-lg border border-slate-200 overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">Production Orders</h2>
        </div>
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase">
                <tr>
                  <th className="px-4 py-3">Order #</th>
                  <th className="px-4 py-3">Product</th>
                  <th className="px-4 py-3">Factory / Line</th>
                  <th className="px-4 py-3">Progress</th>
                  <th className="px-4 py-3">WIP</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {ordersData?.results.map((order) => (
                  <tr key={order.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-semibold text-slate-900">{order.order_number}</td>
                    <td className="px-4 py-3">
                      <div className="font-medium text-slate-800">{order.product_name}</div>
                      <div className="text-slate-400">{order.product_sku}</div>
                    </td>
                    <td className="px-4 py-3 text-slate-600">
                      <div>{order.factory_name}</div>
                      <div className="text-slate-400">{order.line_name}</div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="font-medium">{order.produced_quantity} / {order.target_quantity} ({order.completion_percentage}%)</div>
                      <div className="w-28 h-1.5 bg-slate-200 rounded-full mt-1">
                        <div className="h-1.5 bg-blue-600 rounded-full" style={{ width: `${order.completion_percentage}%` }} />
                      </div>
                    </td>
                    <td className="px-4 py-3 text-slate-700">{order.wip_inventory}</td>
                    <td className="px-4 py-3"><StatusBadge status={order.status} /></td>
                    <td className="px-4 py-3">
                      {hasPermission("production.manage") && (
                        <select
                          aria-label={`Change status for ${order.order_number}`}
                          value={order.status}
                          onChange={(e) => statusMutation.mutate({ id: order.id, status: e.target.value })}
                          className="px-2 py-1 border border-slate-300 rounded text-xs bg-white"
                        >
                          <option value="scheduled">Scheduled</option>
                          <option value="in_progress">In Progress</option>
                          <option value="paused">Paused</option>
                          <option value="completed">Completed</option>
                          <option value="delayed">Delayed</option>
                          <option value="cancelled">Cancelled</option>
                        </select>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={orderModalOpen} onClose={() => setOrderModalOpen(false)} title="Create Production Order">
        <form onSubmit={orderForm.handleSubmit((d) => createOrderMutation.mutate(d))} className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Order Number</label>
            <input {...orderForm.register("order_number")} placeholder="PO-2026-9001" className="w-full px-3 py-2 text-sm border rounded-md" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Product Name</label>
              <input {...orderForm.register("product_name")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Product SKU</label>
              <input {...orderForm.register("product_sku")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Factory</label>
              <select {...orderForm.register("factory")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Factory</option>
                {factoriesData?.results.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Production Line</label>
              <select {...orderForm.register("production_line")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="">Select Line</option>
                {linesData?.results.map((l) => <option key={l.id} value={l.id}>{l.name}</option>)}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Target Quantity</label>
              <input type="number" {...orderForm.register("target_quantity")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Priority</label>
              <select {...orderForm.register("priority")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
          </div>
          <button type="submit" className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md">
            Create Order
          </button>
        </form>
      </Modal>

      <Modal open={outputModalOpen} onClose={() => setOutputModalOpen(false)} title="Record Production Output">
        <form onSubmit={outputForm.handleSubmit((d) => recordOutputMutation.mutate(d))} className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Production Order</label>
            <select {...outputForm.register("production_order")} className="w-full px-3 py-2 text-sm border rounded-md bg-white">
              <option value="">Select Order</option>
              {ordersData?.results.map((o) => <option key={o.id} value={o.id}>{o.order_number} - {o.product_name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Produced Qty</label>
              <input type="number" {...outputForm.register("quantity_produced")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Defective Qty</label>
              <input type="number" {...outputForm.register("quantity_defective")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">WIP Units</label>
              <input type="number" {...outputForm.register("wip_units")} className="w-full px-3 py-2 text-sm border rounded-md" />
            </div>
          </div>
          <button type="submit" className="w-full py-2 bg-emerald-600 text-white text-sm font-semibold rounded-md">
            Submit Output
          </button>
        </form>
      </Modal>
    </div>
  );
};
