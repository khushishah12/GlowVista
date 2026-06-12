import { motion } from 'framer-motion';

export default function Spinner({ size = 'md', text = '' }) {
  const sizes = { sm: 'h-6 w-6', md: 'h-10 w-10', lg: 'h-14 w-14' };

  return (
    <div className="flex flex-col items-center justify-center gap-3 py-16">
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
        className={`relative ${sizes[size]}`}
      >
        <svg className="h-full w-full" viewBox="0 0 50 50">
          <circle cx="25" cy="25" r="20" fill="none" className="stroke-gray-200 dark:stroke-gray-700" strokeWidth="4" />
          <motion.circle
            cx="25" cy="25" r="20" fill="none"
            stroke="url(#gradient)" strokeWidth="4" strokeLinecap="round"
            strokeDasharray="126" strokeDashoffset="40"
          />
          <defs>
            <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#8B5CF6" />
              <stop offset="100%" stopColor="#EC4899" />
            </linearGradient>
          </defs>
        </svg>
      </motion.div>
      {text && (
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="text-sm text-gray-400"
        >
          {text}
        </motion.p>
      )}
    </div>
  );
}
