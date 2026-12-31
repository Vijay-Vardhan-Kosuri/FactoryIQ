import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const COLORS = ["#2563eb", "#0f766e", "#d97706", "#dc2626", "#7c3aed", "#0284c7"];

export const SimpleBarChart: React.FC<{
  data: Array<Record<string, unknown>>;
  xKey: string;
  bars: Array<{ key: string; name: string; color?: string }>;
  height?: number;
}> = ({ data, xKey, bars, height = 280 }) => (
  <ResponsiveContainer width="100%" height={height}>
    <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 5 }}>
      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
      <XAxis dataKey={xKey} tick={{ fontSize: 11, fill: "#475569" }} />
      <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
      <Tooltip />
      <Legend wrapperStyle={{ fontSize: 12 }} />
      {bars.map((b, i) => (
        <Bar key={b.key} dataKey={b.key} name={b.name} fill={b.color || COLORS[i % COLORS.length]} radius={[3, 3, 0, 0]} />
      ))}
    </BarChart>
  </ResponsiveContainer>
);

export const SimpleLineChart: React.FC<{
  data: Array<Record<string, unknown>>;
  xKey: string;
  lines: Array<{ key: string; name: string; color?: string }>;
  height?: number;
}> = ({ data, xKey, lines, height = 280 }) => (
  <ResponsiveContainer width="100%" height={height}>
    <LineChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 5 }}>
      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
      <XAxis dataKey={xKey} tick={{ fontSize: 11, fill: "#475569" }} />
      <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
      <Tooltip />
      <Legend wrapperStyle={{ fontSize: 12 }} />
      {lines.map((l, i) => (
        <Line
          key={l.key}
          type="monotone"
          dataKey={l.key}
          name={l.name}
          stroke={l.color || COLORS[i % COLORS.length]}
          strokeWidth={2}
          dot={{ r: 3 }}
        />
      ))}
    </LineChart>
  </ResponsiveContainer>
);

export const SimplePieChart: React.FC<{
  data: Array<{ name: string; value: number }>;
  height?: number;
}> = ({ data, height = 260 }) => (
  <ResponsiveContainer width="100%" height={height}>
    <PieChart>
      <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={85} label>
        {data.map((_, i) => (
          <Cell key={i} fill={COLORS[i % COLORS.length]} />
        ))}
      </Pie>
      <Tooltip />
      <Legend wrapperStyle={{ fontSize: 12 }} />
    </PieChart>
  </ResponsiveContainer>
);
