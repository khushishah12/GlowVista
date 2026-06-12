import { motion } from 'framer-motion';

export default function ImprovementBadge({ value, label, suffix = '' }) {
  const num = Number(value);
  const isUp = num > 0;
  const isDown = num < 0;
  const abs = Math.abs(num);

  const bg = isUp ? 'bg-green-50 text-green-700 border-green-200 dark:bg-green-950/50 dark:text-green-400 dark:border-green-900' : isDown ? 'bg-red-50 text-red-700 border-red-200 dark:bg-red-950/50 dark:text-red-400 dark:border-red-900' : 'bg-gray-50 text-gray-500 border-gray-200 dark:bg-gray-800 dark:text-gray-400 dark:border-gray-700';

  return (
    <motion.div
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.3 }}
      className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 ${bg}`}
    >
      {isUp && (
        <svg className="h-4 w-4 text-green-500" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 4l8 10H4l8-10z" />
        </svg>
      )}
      {isDown && (
        <svg className="h-4 w-4 text-red-500" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 20l-8-10h16l-8 10z" />
        </svg>
      )}
      {!isUp && !isDown && (
        <svg className="h-4 w-4 text-gray-400" viewBox="0 0 24 24" fill="currentColor">
          <path d="M4 12h16" stroke="currentColor" strokeWidth="2" fill="none" />
        </svg>
      )}
      <div>
        {label && <p className="text-xs text-gray-400 dark:text-gray-500">{label}</p>}
        <span className="text-sm font-bold">{abs}{suffix}</span>
      </div>
    </motion.div>
  );
}
