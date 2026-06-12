import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useAnalysis } from '../hooks/useAnalysis';
import Card from '../components/ui/Card';
import ProgressChart from '../components/features/ProgressChart';
import TrendChart from '../components/features/TrendChart';
import ImprovementBadge from '../components/features/ImprovementBadge';
import ComparisonCard from '../components/features/ComparisonCard';
import Spinner from '../components/ui/Spinner';
import Skeleton from '../components/ui/Skeleton';

const container = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.06 },
  },
};

const item = {
  hidden: { opacity: 0, y: 16 },
  show: { opacity: 1, y: 0 },
};

export default function Progress() {
  const { getProgress, getHistory, getTrends, getImprovement, getComparison } = useAnalysis();
  const [data, setData] = useState([]);
  const [history, setHistory] = useState([]);
  const [trends, setTrends] = useState({ weeks: [], count: 0 });
  const [improvement, setImprovement] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [days, setDays] = useState(30);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const [prog, hist, tr, imp, comp] = await Promise.all([
          getProgress(days),
          getHistory(1, 50),
          getTrends(days),
          getImprovement(days),
          getComparison(7, 7),
        ]);
        setData(prog);
        setHistory(hist.rows || []);
        setTrends(tr);
        setImprovement(imp);
        setComparison(comp);
      } catch { /* ignore */ }
      setLoading(false);
    })();
  }, [days]);

  const ranges = [7, 30, 60, 90];

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <Skeleton className="h-8 w-48" />
          <div className="flex gap-2"><Skeleton className="h-8 w-12" /><Skeleton className="h-8 w-12" /><Skeleton className="h-8 w-12" /><Skeleton className="h-8 w-12" /></div>
        </div>
        <div className="grid grid-cols-3 gap-4"><Skeleton className="h-20" /><Skeleton className="h-20" /><Skeleton className="h-20" /></div>
        <Skeleton className="h-72" />
        <Skeleton className="h-72" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6">
      <motion.div variants={item} className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Progress Tracking</h1>
          <p className="mt-1 text-sm text-gray-400">Monitor your skin health over time</p>
        </div>
        <div className="flex gap-2">
          {ranges.map((d) => (
            <motion.button
              key={d}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setDays(d)}
              className={`cursor-pointer rounded-xl px-4 py-2 text-sm font-medium transition-all duration-200 ${
                days === d
                  ? 'bg-gradient-to-r from-primary to-secondary text-white shadow-md'
                  : 'bg-white/60 text-gray-500 hover:bg-white/80 hover:text-gray-700 border border-white/30 dark:bg-gray-800/60 dark:text-gray-400 dark:hover:bg-gray-800 dark:hover:text-gray-200 dark:border-gray-700/30'
              }`}
            >
              {d}d
            </motion.button>
          ))}
        </div>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card glass>
          <p className="mb-2 text-xs font-medium tracking-wide text-gray-400 uppercase dark:text-gray-500">Skin Health</p>
          <ImprovementBadge value={improvement?.skin_score ?? 0} />
        </Card>
        <Card glass>
          <p className="mb-2 text-xs font-medium tracking-wide text-gray-400 uppercase dark:text-gray-500">Acne</p>
          <ImprovementBadge value={improvement?.acne_score ?? 0} />
        </Card>
        <Card glass>
          <p className="mb-2 text-xs font-medium tracking-wide text-gray-400 uppercase dark:text-gray-500">Dark Circles</p>
          <ImprovementBadge value={improvement?.darkcircle_score ?? 0} />
        </Card>
      </motion.div>

      {improvement && improvement.enough_data && (
        <motion.div variants={item}>
          <Card glass>
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Period Breakdown</h3>
              <span className="text-[11px] text-gray-400 dark:text-gray-500">
                {improvement.record_count} records
              </span>
            </div>
            <p className="mb-4 text-[11px] text-gray-400 dark:text-gray-500">
              {improvement.first_period?.label} &rarr; {improvement.second_period?.label}
            </p>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              {[
                { label: 'Skin Health', first: improvement.first_period?.avg_skin, second: improvement.second_period?.avg_skin, change: improvement.skin_score, color: 'text-primary' },
                { label: 'Acne', first: improvement.first_period?.avg_acne, second: improvement.second_period?.avg_acne, change: improvement.acne_score, color: 'text-green-600' },
                { label: 'Dark Circles', first: improvement.first_period?.avg_dark, second: improvement.second_period?.avg_dark, change: improvement.darkcircle_score, color: 'text-amber-600' },
              ].map((m) => (
                <div key={m.label} className="rounded-xl bg-white/60 px-4 py-3 text-center dark:bg-gray-800/60">
                  <p className={`text-sm font-medium ${m.color}`}>{m.label}</p>
                  <p className="mt-1 text-xs text-gray-400 dark:text-gray-500">{m.first} &rarr; <span className="font-semibold text-foreground">{m.second}</span></p>
                  <div className="mt-1">
                    <ImprovementBadge value={m.change} />
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </motion.div>
      )}

      <motion.div variants={item} className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <Card glass>
            <h2 className="mb-4 text-sm font-semibold text-gray-700 dark:text-gray-300">Score Trends</h2>
            <ProgressChart data={data} />
          </Card>
        </div>
        <div>
          <ComparisonCard data={comparison} />
        </div>
      </motion.div>

      <motion.div variants={item}>
        <Card glass>
          <h2 className="mb-4 text-sm font-semibold text-gray-700 dark:text-gray-300">Weekly Averages</h2>
          <TrendChart data={trends.weeks} type="bar" />
          {trends.count === 0 && <p className="py-4 text-center text-gray-400">No weekly data available.</p>}
        </Card>
      </motion.div>

      <motion.div variants={item}>
        <Card glass>
          <h2 className="mb-4 text-sm font-semibold text-gray-700 dark:text-gray-300">Analysis History</h2>
          {history.length === 0 ? (
            <p className="py-4 text-center text-gray-400">No records yet.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-gray-100 text-[11px] font-medium tracking-wide text-gray-400 uppercase dark:border-gray-800 dark:text-gray-500">
                    <th className="py-3 pr-4">Date</th>
                    <th className="py-3 pr-4">Skin</th>
                    <th className="py-3 pr-4">Acne</th>
                    <th className="py-3 pr-4">Dark Circles</th>
                    <th className="py-3 pr-4">Tone</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((r, i) => (
                    <motion.tr
                      key={r.id}
                      initial={{ opacity: 0, x: -8 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.02 }}
                      className="border-b border-gray-50 transition-colors hover:bg-white/50 dark:border-gray-800/50 dark:hover:bg-gray-800/50"
                    >
                      <td className="py-3 pr-4 text-sm font-medium text-foreground">{r.analysis_date}</td>
                      <td className="py-3 pr-4">
                        <span className="rounded-md bg-primary/10 px-2 py-0.5 text-xs font-semibold text-primary">{r.skin_score}</span>
                      </td>
                      <td className="py-3 pr-4">
                        <span className="rounded-md bg-green-50 px-2 py-0.5 text-xs font-semibold text-green-600 dark:bg-green-950/50 dark:text-green-400">{r.acne_score}</span>
                      </td>
                      <td className="py-3 pr-4">
                        <span className="rounded-md bg-amber-50 px-2 py-0.5 text-xs font-semibold text-amber-600 dark:bg-amber-950/50 dark:text-amber-400">{r.darkcircle_score}</span>
                      </td>
                      <td className="py-3 pr-4 text-sm capitalize text-gray-500 dark:text-gray-400">{r.skin_tone}</td>
                    </motion.tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </motion.div>
    </motion.div>
  );
}
