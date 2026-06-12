import { motion } from 'framer-motion';

export default function Skeleton({ className = '', count = 1 }) {
  const bars = Array.from({ length: count });

  return (
    <div className="space-y-3">
      {bars.map((_, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0.5 }}
          animate={{ opacity: [0.5, 0.8, 0.5] }}
          transition={{ repeat: Infinity, duration: 1.5, ease: 'easeInOut', delay: i * 0.1 }}
          className={`rounded-xl bg-gradient-to-r from-gray-100 via-gray-200 to-gray-100 dark:from-gray-800 dark:via-gray-700 dark:to-gray-800 ${className}`}
        />
      ))}
    </div>
  );
}
