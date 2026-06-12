import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../hooks/useAuth';
import { useAnalysis } from '../hooks/useAnalysis';
import Card from '../components/ui/Card';
import StatCard from '../components/ui/StatCard';
import ProgressChart from '../components/features/ProgressChart';
import ImprovementBadge from '../components/features/ImprovementBadge';
import SnapshotCompare from '../components/features/SnapshotCompare';
import Button from '../components/ui/Button';
import Spinner from '../components/ui/Spinner';
import Skeleton from '../components/ui/Skeleton';

export default function Dashboard() {
  const { user } = useAuth();
  const { getProgress, getHistory, getImprovement, getLatestCompare } = useAnalysis();
  const [latest, setLatest] = useState(null);
  const [progress, setProgress] = useState([]);
  const [improvement, setImprovement] = useState(null);
  const [snapCompare, setSnapCompare] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    (async () => {
      try {
        const [hist, prog, imp, snap] = await Promise.all([
          getHistory(1, 1),
          getProgress(30),
          getImprovement(30),
          getLatestCompare(),
        ]);
        setLatest(hist.rows?.[0] || null);
        setProgress(prog);
        setImprovement(imp);
        setSnapCompare(snap);
      } catch { /* ignore */ }
      setLoading(false);
    })();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-10 w-36" />
        </div>
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Skeleton className="h-56" />
          <Skeleton className="h-56" />
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <Skeleton className="h-24" />
          <Skeleton className="h-24" />
          <Skeleton className="h-24" />
        </div>
        <Skeleton className="h-80" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <motion.h1
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            className="text-2xl font-bold text-foreground"
          >
            Welcome, {user?.username}
          </motion.h1>
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.1 }}
            className="mt-1 text-sm text-gray-400"
          >
            Here's your skin health overview
          </motion.p>
        </div>
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.15 }}
        >
          <Button onClick={() => navigate('/camera')} className="px-6 py-3">
            <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
            </svg>
            New Analysis
          </Button>
        </motion.div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {latest ? (
          <Card glass>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Latest Analysis</h2>
              <span className="rounded-full bg-primary/10 px-3 py-0.5 text-[11px] font-medium text-primary">
                {latest.analysis_date}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-4">
              <StatCard label="Skin Health" value={latest.skin_score} color="#8B5CF6" icon={'\u2661'} />
              <StatCard label="Acne" value={latest.acne_score} color="#22C55E" icon={'\u25CF'} />
              <StatCard label="Dark Circles" value={latest.darkcircle_score} color="#F59E0B" icon={'\u25CB'} />
            </div>
            <div className="mt-4 flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary/5 via-secondary/5 to-accent/5 px-4 py-2.5">
              <span className="text-xs text-gray-400 dark:text-gray-500">Skin tone:</span>
              <span className="rounded-full bg-white/80 px-3 py-0.5 text-xs font-semibold capitalize shadow-sm dark:bg-gray-800/80">
                {latest.skin_tone}
              </span>
            </div>
          </Card>
        ) : (
          <Card glass>
            <div className="flex flex-col items-center justify-center py-10">
              <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-primary/10 to-secondary/10">
                <svg className="h-8 w-8 text-primary/40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6.827 6.175A2.31 2.31 0 015.186 7.23c-.38.054-.757.112-1.134.175C2.999 7.58 2.25 8.507 2.25 9.574V18a2.25 2.25 0 002.25 2.25h15A2.25 2.25 0 0021.75 18V9.574c0-1.067-.75-1.994-1.802-2.169a47.865 47.865 0 00-1.134-.175 2.31 2.31 0 01-1.64-1.055l-.822-1.316a2.192 2.192 0 00-1.736-1.039 48.774 48.774 0 00-5.232 0 2.192 2.192 0 00-1.736 1.039l-.821 1.316z" />
                </svg>
              </div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">No analyses yet</p>
          <p className="mt-1 text-xs text-gray-400 dark:text-gray-500">Start with a camera capture</p>
            </div>
          </Card>
        )}

        <SnapshotCompare data={snapCompare} />
      </div>

      {improvement && improvement.enough_data && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="rounded-[1.25rem] border border-white/50 bg-white/60 p-5 backdrop-blur-sm dark:border-gray-800/50 dark:bg-gray-900/60"
        >
          <h3 className="mb-4 text-sm font-semibold text-gray-700 dark:text-gray-300">30-Day Improvement</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="flex items-center justify-between rounded-xl bg-white/70 px-4 py-3 dark:bg-gray-800/70">
              <span className="text-sm font-medium text-primary">Skin Health</span>
              <ImprovementBadge value={improvement.skin_score} />
            </div>
            <div className="flex items-center justify-between rounded-xl bg-white/70 px-4 py-3 dark:bg-gray-800/70">
              <span className="text-sm font-medium text-green-600 dark:text-green-400">Acne</span>
              <ImprovementBadge value={improvement.acne_score} />
            </div>
            <div className="flex items-center justify-between rounded-xl bg-white/70 px-4 py-3 dark:bg-gray-800/70">
              <span className="text-sm font-medium text-amber-600 dark:text-amber-400">Dark Circles</span>
              <ImprovementBadge value={improvement.darkcircle_score} />
            </div>
          </div>
        </motion.div>
      )}

      <Card glass>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300">30-Day Progress</h2>
          <button
            onClick={() => navigate('/progress')}
            className="cursor-pointer text-xs font-medium text-primary transition-colors hover:text-primary-dark dark:hover:text-primary-light"
          >
            View full report &rarr;
          </button>
        </div>
        <ProgressChart data={progress} />
      </Card>
    </div>
  );
}
