import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { motion } from 'framer-motion';
import Skeleton from '../ui/Skeleton';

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

export default function ProgressChart({ data }) {
  if (!data || data.length === 0) {
    return <p className="py-8 text-center text-gray-400">No progress data yet.</p>;
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <ResponsiveContainer width="100%" height={320}>
        <AreaChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="skinGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8B5CF6" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#8B5CF6" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="acneGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#22C55E" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#22C55E" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="darkGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#F59E0B" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#F59E0B" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" className="stroke-gray-100 dark:stroke-gray-800" />
          <XAxis dataKey="analysis_date" tick={{ fontSize: 11, fill: '#9CA3AF' }} axisLine={false} tickLine={false} className="dark:opacity-60" />
          <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#9CA3AF' }} axisLine={false} tickLine={false} width={35} className="dark:opacity-60" />
          <Tooltip content={<CustomTooltip />} cursor={{ stroke: '#E5E7EB', strokeWidth: 1 }} wrapperStyle={{ outline: 'none' }} />
          <Area type="monotone" dataKey="skin_score" stroke="#8B5CF6" fill="url(#skinGrad)" strokeWidth={2.5} name="Skin Health" dot={{ fill: '#8B5CF6', strokeWidth: 0, r: 3 }} activeDot={{ r: 5, strokeWidth: 0 }} />
          <Area type="monotone" dataKey="acne_score" stroke="#22C55E" fill="url(#acneGrad)" strokeWidth={2.5} name="Acne" dot={{ fill: '#22C55E', strokeWidth: 0, r: 3 }} activeDot={{ r: 5, strokeWidth: 0 }} />
          <Area type="monotone" dataKey="darkcircle_score" stroke="#F59E0B" fill="url(#darkGrad)" strokeWidth={2.5} name="Dark Circles" dot={{ fill: '#F59E0B', strokeWidth: 0, r: 3 }} activeDot={{ r: 5, strokeWidth: 0 }} />
        </AreaChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
