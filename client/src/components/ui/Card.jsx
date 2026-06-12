import { motion } from 'framer-motion';

export default function Card({ children, className = '', hover = false, glass = false }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: 'easeOut' }}
      whileHover={hover ? { y: -2, boxShadow: '0 12px 40px rgba(139,92,246,0.08)' } : {}}
      className={`rounded-[1.25rem] border border-white/50 p-6 shadow-[0_4px_24px_rgba(0,0,0,0.04),0_1px_4px_rgba(0,0,0,0.02)] transition-all duration-300 dark:border-gray-800/50 ${glass ? 'bg-white/80 backdrop-blur-xl dark:bg-gray-900/80' : 'bg-white dark:bg-gray-900'} ${className}`}
    >
      {children}
    </motion.div>
  );
}
