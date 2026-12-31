import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Play, Radio, Upload } from "lucide-react";
import { sensorsApi } from "../../api/services";
import { getApiErrorMessage } from "../../api/client";
import { LoadingSpinner, Modal, PageHeader, StatusBadge } from "../../components/common";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { useWebSocket } from "../../hooks/useWebSocket";
import { formatDateTime } from "../../utils/formatters";

export const SensorsPage: React.FC = () => {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const queryClient = useQueryClient();
  const [ingestOpen, setIngestOpen] = useState(false);
  const [sensorCode, setSensorCode] = useState("");
  const [readingVal, setReadingVal] = useState("65.5");

  const { connected } = useWebSocket("/sensors/", () => {
    void queryClient.invalidateQueries({ queryKey: ["sensor-readings"] });
    void queryClient.invalidateQueries({ queryKey: ["sensor-devices"] });
  });

  const { data: devices, isLoading } = useQuery({
    queryKey: ["sensor-devices"],
    queryFn: async () => (await sensorsApi.listDevices()).data,
  });

  const { data: readings } = useQuery({
    queryKey: ["sensor-readings"],
    queryFn: async () => (await sensorsApi.listReadings()).data,
  });

  const simulateMutation = useMutation({
    mutationFn: () => sensorsApi.simulate(),
    onSuccess: (res) => {
      showToast("success", `Simulated ${res.data.simulated_count} IoT readings`, "Values tagged as simulated telemetry.");
      void queryClient.invalidateQueries({ queryKey: ["sensor-readings"] });
      void queryClient.invalidateQueries({ queryKey: ["sensor-devices"] });
    },
    onError: (err) => showToast("error", "Simulation failed", getApiErrorMessage(err)),
  });

  const ingestMutation = useMutation({
    mutationFn: () => sensorsApi.ingest({ sensor_code: sensorCode, value: parseFloat(readingVal), source: "rest" }),
    onSuccess: () => {
      showToast("success", "Sensor reading ingested");
      setIngestOpen(false);
      void queryClient.invalidateQueries({ queryKey: ["sensor-readings"] });
    },
    onError: (err) => showToast("error", "Ingestion rejected", getApiErrorMessage(err)),
  });

  return (
    <div>
      <PageHeader
        title="IoT Integration & Sensor Telemetry"
        subtitle="Manage MQTT/REST industrial sensors, thresholds, and simulated telemetry streams."
        actions={
          <>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-medium bg-slate-100 text-slate-700">
              <Radio className={`h-3.5 w-3.5 ${connected ? "text-emerald-600" : "text-slate-400"}`} />
              {connected ? "Telemetry WS Active" : "Standby"}
            </span>
            {hasPermission("sensors.manage") && (
              <>
                <button
                  type="button"
                  onClick={() => setIngestOpen(true)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 rounded-md hover:bg-slate-50"
                >
                  <Upload className="h-3.5 w-3.5" /> Ingest Reading
                </button>
                <button
                  type="button"
                  onClick={() => simulateMutation.mutate()}
                  disabled={simulateMutation.isPending}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  <Play className="h-3.5 w-3.5" /> {simulateMutation.isPending ? "Simulating..." : "Run IoT Simulator"}
                </button>
              </>
            )}
          </>
        }
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border border-slate-200 overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200 font-semibold text-sm text-slate-900">
            Registered Sensors ({devices?.count ?? 0})
          </div>
          {isLoading ? (
            <LoadingSpinner />
          ) : (
            <div className="overflow-x-auto max-h-[480px]">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 border-b text-slate-500 uppercase">
                  <tr>
                    <th className="px-3 py-2.5">Sensor</th>
                    <th className="px-3 py-2.5">Machine</th>
                    <th className="px-3 py-2.5">Thresholds</th>
                    <th className="px-3 py-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {devices?.results.map((s) => (
                    <tr key={s.id}>
                      <td className="px-3 py-2.5">
                        <div className="font-semibold text-slate-900">{s.sensor_code}</div>
                        <div className="text-slate-400">{s.sensor_type} ({s.unit})</div>
                      </td>
                      <td className="px-3 py-2.5">{s.machine_code}</td>
                      <td className="px-3 py-2.5">{s.min_threshold} – {s.max_threshold} {s.unit}</td>
                      <td className="px-3 py-2.5"><StatusBadge status={s.connectivity_status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="bg-white rounded-lg border border-slate-200 overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200 font-semibold text-sm text-slate-900">
            Recent Telemetry Stream
          </div>
          <div className="overflow-x-auto max-h-[480px]">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b text-slate-500 uppercase">
                <tr>
                  <th className="px-3 py-2.5">Sensor</th>
                  <th className="px-3 py-2.5">Value</th>
                  <th className="px-3 py-2.5">Source</th>
                  <th className="px-3 py-2.5">Flag</th>
                  <th className="px-3 py-2.5">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {readings?.results.map((r) => (
                  <tr key={r.id}>
                    <td className="px-3 py-2.5 font-medium">{r.sensor_code}</td>
                    <td className="px-3 py-2.5 font-semibold">{r.value} {r.unit}</td>
                    <td className="px-3 py-2.5 uppercase text-slate-500">{r.source} {r.is_simulated ? "(Sim)" : ""}</td>
                    <td className="px-3 py-2.5">
                      <StatusBadge status={r.is_anomaly ? "critical" : "running"} />
                    </td>
                    <td className="px-3 py-2.5 text-slate-500">{formatDateTime(r.recorded_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <Modal open={ingestOpen} onClose={() => setIngestOpen(false)} title="Manual REST Sensor Ingestion">
        <div className="space-y-3">
          <div>
            <label className="block text-xs font-medium mb-1">Sensor Code</label>
            <select
              value={sensorCode}
              onChange={(e) => setSensorCode(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded-md bg-white"
            >
              <option value="">Select Sensor</option>
              {devices?.results.map((d) => (
                <option key={d.id} value={d.sensor_code}>{d.sensor_code} ({d.sensor_type})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Numeric Value</label>
            <input
              type="number"
              step="0.1"
              value={readingVal}
              onChange={(e) => setReadingVal(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded-md"
            />
          </div>
          <button
            type="button"
            onClick={() => ingestMutation.mutate()}
            className="w-full py-2 bg-blue-600 text-white text-sm font-semibold rounded-md"
          >
            Submit Telemetry
          </button>
        </div>
      </Modal>
    </div>
  );
};
