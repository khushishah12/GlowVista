import { motion } from 'framer-motion';
import { useEffect, useState } from 'react';

export default function StatCard({ label, value, suffix = '', icon, color = '#8B5CF6', trend }) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    const duration = 700;
    const steps = 25;
    const interval = duration / steps;
    let step = 0;
    const timer = setInterval(() => {
      step++;
      const progress = Math.min(step / steps, 1);
      setCount(Math.round(progress * value));
      if (step >= steps) clearInterval(timer);
    }, interval);
    return () => clearInterval(timer);
  }, [value]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
      whileHover={{ y: -2, boxShadow: '0 12px 40px rgba(139,92,246,0.08)' }}
      className="rounded-[1.25rem] border border-white/50 bg-white/80 p-5 backdrop-blur-xl transition-all duration-300 dark:border-gray-800/50 dark:bg-gray-900/80"
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium tracking-wide text-gray-400 uppercase dark:text-gray-500">{label}</p>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="text-2xl font-bold" style={{ color }}>{count}</span>
            {suffix && <span className="text-sm text-gray-400 dark:text-gray-500">{suffix}</span>}
          </div>
          {trend !== undefined && (
            <div className="mt-1 flex items-center gap-1">
              <svg className={`h-3 w-3 ${trend >= 0 ? 'text-green-500' : 'text-red-500'}`} viewBox="0 0 24 24" fill="currentColor">
                {trend >= 0
                  ? <path d="M12 4l8 10H4l8-10z" />
                  : <path d="M12 20l-8-10h16l-8 10z" />
                }
              </svg>
              <span className={`text-xs font-medium ${trend >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {Math.abs(trend)}{suffix}
              </span>
            </div>
          )}
        </div>
        {icon && (
          <div className="flex h-10 w-10 items-center justify-center rounded-xl" style={{ backgroundColor: `${color}15` }}>
            <span className="text-lg" style={{ color }}>{icon}</span>
          </div>
        )}
      </div>
    </motion.div>
  );
}
