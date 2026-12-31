import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function PerformanceChart({ subjects }) {
  return (
    <div className="chart-wrap" role="img" aria-label="Bar chart of scores by subject">
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={subjects} margin={{ top: 12, right: 12, left: -18, bottom: 8 }}>
          <CartesianGrid stroke="#edf0f5" vertical={false} />
          <XAxis dataKey="subject" tickLine={false} axisLine={false} />
          <YAxis domain={[0, 100]} tickLine={false} axisLine={false} />
          <Tooltip formatter={(value) => [`${value}%`, "Score"]} />
          <Bar dataKey="score" radius={[7, 7, 0, 0]} maxBarSize={54}>
            {subjects.map((item) => (
              <Cell key={item.subject} fill={item.score < 50 ? "#e77b69" : "#5476e8"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
