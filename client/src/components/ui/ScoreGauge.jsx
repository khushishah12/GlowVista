import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

export default function ScoreGauge({ value, label, color = '#8B5CF6', size = 'md' }) {
  const [count, setCount] = useState(0);
  const r = size === 'lg' ? 70 : 54;
  const circumference = 2 * Math.PI * r;
  const [offset, setOffset] = useState(circumference);

  useEffect(() => {
    const duration = 800;
    const steps = 30;
    const interval = duration / steps;
    let step = 0;

    const timer = setInterval(() => {
      step++;
      const progress = Math.min(step / steps, 1);
      const current = Math.round(progress * value);
      setCount(current);
      setOffset(circumference - (progress * value / 100) * circumference);
      if (step >= steps) clearInterval(timer);
    }, interval);

    return () => clearInterval(timer);
  }, [value]);

  const strokeGradient = value >= 80 ? '#22C55E' : value >= 50 ? '#F59E0B' : '#EF4444';

  const dimensions = size === 'lg' ? 'w-40 h-40' : 'w-[140px] h-[140px]';
  const textSize = size === 'lg' ? 'text-3xl' : 'text-2xl';

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
      className="flex flex-col items-center"
    >
      <div className={`relative ${dimensions}`}>
        <svg width="100%" height="100%" className="-rotate-90">
          <circle cx="50%" cy="50%" r={r} fill="none" className="stroke-gray-100 dark:stroke-gray-800" strokeWidth="10" />
          <motion.circle
            cx="50%" cy="50%" r={r} fill="none"
            stroke={strokeGradient} strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 0.8s ease-out' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <motion.span
            key={count}
            initial={{ y: 4, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            className={`font-bold ${textSize}`}
            style={{ color: strokeGradient }}
          >
            {count}
          </motion.span>
        </div>
      </div>
      <span className="mt-2 text-xs font-medium text-gray-500 tracking-wide uppercase dark:text-gray-400">{label}</span>
    </motion.div>
  );
}
