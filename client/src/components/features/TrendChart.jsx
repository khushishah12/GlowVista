import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { motion } from 'framer-motion';

const COLORS = {
  avg_skin_score: '#8B5CF6',
  avg_acne_score: '#22C55E',
  avg_darkcircle_score: '#F59E0B',
};

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="glass-strong rounded-xl border border-white/30 px-4 py-3 shadow-lg">
        <p className="mb-2 text-xs font-medium text-gray-500">{label}</p>
        {payload.map((p) => (
          <div key={p.dataKey} className="flex items-center gap-2 text-sm">
            <span className="h-2 w-2 rounded-full" style={{ backgroundColor: p.color }} />
            <span className="text-gray-500">{p.name}:</span>
            <span className="font-semibold">{p.value}</span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default function TrendChart({ data, type = 'line' }) {
  if (!data || data.length === 0) {
    return <p className="py-8 text-center text-gray-400">No trend data yet.</p>;
  }

  const chartData = data.map((w) => ({
    ...w,
    week_label: w.week_start
      ? new Date(w.week_start + 'T00:00:00').toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
      : w.week_key,
  }));

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" className="stroke-gray-100 dark:stroke-gray-800" />
          <XAxis dataKey="week_label" tick={{ fontSize: 11, fill: '#9CA3AF' }} axisLine={false} tickLine={false} className="dark:opacity-60" />
          <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#9CA3AF' }} axisLine={false} tickLine={false} width={35} className="dark:opacity-60" />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: '#F9FAFB' }} wrapperStyle={{ outline: 'none' }} />
          <Legend
            formatter={(value) => {
              const names = { avg_skin_score: 'Skin Health', avg_acne_score: 'Acne', avg_darkcircle_score: 'Dark Circles' };
              return <span className="text-xs text-gray-500 dark:text-gray-400">{names[value] || value}</span>;
            }}
          />
          <Bar dataKey="avg_skin_score" fill={COLORS.avg_skin_score} name="avg_skin_score" radius={[6, 6, 0, 0]} maxBarSize={32} />
          <Bar dataKey="avg_acne_score" fill={COLORS.avg_acne_score} name="avg_acne_score" radius={[6, 6, 0, 0]} maxBarSize={32} />
          <Bar dataKey="avg_darkcircle_score" fill={COLORS.avg_darkcircle_score} name="avg_darkcircle_score" radius={[6, 6, 0, 0]} maxBarSize={32} />
        </BarChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
