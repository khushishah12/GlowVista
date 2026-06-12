import { motion } from 'framer-motion';
import Card from '../ui/Card';

function scoreColor(val) {
  if (val >= 80) return 'text-green-600';
  if (val >= 50) return 'text-amber-600';
  return 'text-red-600';
}

export default function SnapshotCompare({ data }) {
  if (!data) return null;
  if (!data.comparable) {
    return (
      <Card>
        <p className="py-4 text-center text-gray-400">
          Need at least 2 analyses to compare ({data.count} available).
        </p>
      </Card>
    );
  }

  const { latest, previous, change, pct_change } = data;
  const metrics = [
    { label: 'Skin Health', key: 'skin_score', icon: '\u2661' },
    { label: 'Acne', key: 'acne_score', icon: '\u25CF' },
    { label: 'Dark Circles', key: 'darkcircle_score', icon: '\u25CB' },
  ];

  return (
    <Card glass>
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300">Latest vs Previous</h3>
        <div className="flex items-center gap-3 text-[10px] font-medium tracking-wide text-gray-400 uppercase dark:text-gray-500">
          <span>{previous.date}</span>
          <span className="text-gray-300 dark:text-gray-600">&rarr;</span>
          <span>{latest.date}</span>
        </div>
      </div>

      <div className="space-y-3">
        {metrics.map((m, i) => {
          const prevVal = previous[m.key];
          const latestVal = latest[m.key];
          const rawDiff = change[m.key];
          const pctDiff = pct_change[m.key];
          const isUp = rawDiff > 0;
          const isDown = rawDiff < 0;

          return (
            <motion.div
              key={m.key}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.08 }}
              className="flex items-center justify-between rounded-xl bg-white/50 px-4 py-3 dark:bg-gray-800/50"
            >
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{m.icon} {m.label}</span>

              <div className="flex items-center gap-4">
                <span className={`text-sm font-semibold ${scoreColor(prevVal)}`}>{prevVal}</span>
                <span className="text-xs text-gray-300 dark:text-gray-600">&rarr;</span>
                <span className={`text-base font-bold ${scoreColor(latestVal)}`}>{latestVal}</span>
                <div className={`flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold ${isUp ? 'bg-green-50 text-green-600 dark:bg-green-950/50 dark:text-green-400' : isDown ? 'bg-red-50 text-red-600 dark:bg-red-950/50 dark:text-red-400' : 'bg-gray-50 text-gray-400 dark:bg-gray-800 dark:text-gray-500'}`}>
                  {isUp && '\u2191'}
                  {isDown && '\u2193'}
                  {!isUp && !isDown && '\u2192'}
                  {Math.abs(rawDiff)}
                  <span className="text-[10px] opacity-70">({pctDiff > 0 ? '+' : ''}{pctDiff}%)</span>
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {latest.skin_tone !== previous.skin_tone && (
        <p className="mt-3 text-center text-[11px] text-gray-400">
          Skin tone changed from <span className="capitalize">{previous.skin_tone}</span> to <span className="capitalize">{latest.skin_tone}</span>
        </p>
      )}
    </Card>
  );
}
