import { motion } from 'framer-motion';
import Card from '../ui/Card';

export default function ComparisonCard({ data }) {
  if (!data) return null;

  const { recent, previous, change } = data;

  if (recent.records === 0 && previous.records === 0) {
    return (
      <Card glass>
        <p className="py-4 text-center text-gray-400">Insufficient data for comparison.</p>
      </Card>
    );
  }

  const rows = [
    { label: 'Skin Health', key: 'skin_score', color: 'text-primary' },
    { label: 'Acne', key: 'acne_score', color: 'text-green-600' },
    { label: 'Dark Circles', key: 'darkcircle_score', color: 'text-amber-600' },
  ];

  return (
    <Card glass>
      <h3 className="mb-1 text-sm font-semibold text-gray-700 dark:text-gray-300">Period Comparison</h3>
      <p className="mb-4 text-[11px] text-gray-400 dark:text-gray-500">
        Recent {recent.days}d ({recent.records} records) vs Previous {previous.days}d ({previous.records} records)
      </p>
      <div className="space-y-2">
        {rows.map((r, i) => {
          const ch = change[r.key];
          const isUp = ch > 0;
          const isDown = ch < 0;
          const sign = isUp ? '+' : isDown ? '' : '';
          const changeColor = isUp ? 'text-green-600 bg-green-50 dark:text-green-400 dark:bg-green-950/50' : isDown ? 'text-red-600 bg-red-50 dark:text-red-400 dark:bg-red-950/50' : 'text-gray-400 bg-gray-50 dark:text-gray-500 dark:bg-gray-800';

          return (
            <motion.div
              key={r.key}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              className="flex items-center justify-between rounded-xl bg-white/60 px-4 py-3 dark:bg-gray-800/60"
            >
              <span className={`text-sm font-medium ${r.color}`}>{r.label}</span>
              <div className="flex items-center gap-3">
                <span className="text-sm text-gray-400 dark:text-gray-500">{previous[r.key]}</span>
                <span className="text-[10px] text-gray-300 dark:text-gray-600">&rarr;</span>
                <span className="text-sm font-semibold">{recent[r.key]}</span>
                <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${changeColor}`}>
                  {sign}{ch}
                </span>
              </div>
            </motion.div>
          );
        })}
      </div>
    </Card>
  );
}
