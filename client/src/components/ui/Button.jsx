import { motion } from 'framer-motion';

const variants = {
  primary: 'bg-gradient-to-r from-primary to-secondary text-white shadow-[0_4px_14px_rgba(139,92,246,0.3)]',
  secondary: 'bg-white/80 border border-gray-200 text-foreground backdrop-blur-sm hover:border-primary/30 hover:bg-white dark:border-gray-700 dark:bg-gray-800/80 dark:hover:bg-gray-800',
  danger: 'bg-red-500 text-white hover:bg-red-600',
  ghost: 'bg-transparent text-foreground hover:bg-gray-100 dark:hover:bg-gray-800',
  outline: 'bg-transparent border-2 border-primary text-primary hover:bg-primary/5 dark:hover:bg-primary/10',
};

export default function Button({ children, variant = 'primary', loading, className = '', ...props }) {
  return (
    <motion.button
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.97 }}
      transition={{ type: 'spring', stiffness: 400, damping: 17 }}
      className={`inline-flex cursor-pointer items-center justify-center gap-2 rounded-[0.75rem] px-5 py-2.5 text-sm font-semibold transition-all duration-200 disabled:cursor-not-allowed disabled:opacity-50 ${variants[variant]} ${className}`}
      disabled={loading}
      {...props}
    >
      {loading && (
        <svg className="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" opacity="0.25" />
          <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
        </svg>
      )}
      {children}
    </motion.button>
  );
}
