import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAnalysis } from '../hooks/useAnalysis';
import Card from '../components/ui/Card';
import ScoreCard from '../components/features/ScoreCard';
import SnapshotCompare from '../components/features/SnapshotCompare';
import PdfButton from '../components/features/PdfButton';
import Spinner from '../components/ui/Spinner';

export default function AnalysisResult() {
  const { id } = useParams();
  const { getById, getAdjacentCompare } = useAnalysis();
  const [analysis, setAnalysis] = useState(null);
  const [snapCompare, setSnapCompare] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [data, comp] = await Promise.all([
          getById(id),
          getAdjacentCompare(id),
        ]);
        setAnalysis(data);
        setSnapCompare(comp);
      } catch { /* ignore */ }
      setLoading(false);
    })();
  }, [id]);

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-48 animate-pulse rounded-lg bg-gray-200 dark:bg-gray-800" />
        <div className="h-72 animate-pulse rounded-[1.25rem] bg-gray-200 dark:bg-gray-800" />
        <div className="h-56 animate-pulse rounded-[1.25rem] bg-gray-200 dark:bg-gray-800" />
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-red-50 dark:bg-red-950/50">
          <svg className="h-8 w-8 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
          </svg>
        </div>
        <p className="text-lg font-medium text-gray-500 dark:text-gray-400">Analysis not found</p>
        <Link to="/" className="mt-2 text-sm text-primary hover:underline">Back to Dashboard</Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-2xl font-bold text-foreground">Analysis Details</h1>
          <p className="mt-1 text-sm text-gray-400">{analysis.analysis_date}</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
            #{analysis.id}
          </span>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <Card glass>
          <ScoreCard
            skinScore={analysis.skin_score}
            acneScore={analysis.acne_score}
            darkcircleScore={analysis.darkcircle_score}
            skinTone={analysis.skin_tone}
          />
        </Card>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.18 }}
      >
        <SnapshotCompare data={snapCompare} />
      </motion.div>

      {analysis.notes && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.25 }}
        >
          <Card glass>
            <div className="flex items-start gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gray-100 dark:bg-gray-800">
                <svg className="h-4 w-4 text-gray-500 dark:text-gray-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M16.862 4.487l1.687-1.688a1.875 1.875 0 112.652 2.652L10.582 16.07a4.5 4.5 0 01-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 011.13-1.897l8.932-8.931zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0115.75 21H5.25A2.25 2.25 0 013 18.75V8.25A2.25 2.25 0 015.25 6H10" />
                </svg>
              </div>
              <div>
                <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Notes</h2>
                <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">{analysis.notes}</p>
              </div>
            </div>
          </Card>
        </motion.div>
      )}

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="flex items-center justify-between"
      >
        <Link
          to="/progress"
          className="group flex items-center gap-1 text-sm font-medium text-primary transition-colors hover:text-primary-dark"
        >
          View Progress
          <span className="transition-transform group-hover:translate-x-0.5">&rarr;</span>
        </Link>
        <PdfButton analysisId={analysis.id} />
      </motion.div>
    </div>
  );
}
