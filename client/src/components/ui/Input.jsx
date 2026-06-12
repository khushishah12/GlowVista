import { motion } from 'framer-motion';

export default function Input({ label, error, ...props }) {
  return (
    <div className="space-y-1.5">
      {label && (
        <label className="text-sm font-medium text-gray-700 dark:text-gray-300">{label}</label>
      )}
      <motion.div
        initial={false}
        animate={{ borderColor: error ? '#EF4444' : props.value ? '#8B5CF6' : '#D1D5DB' }}
        transition={{ duration: 0.2 }}
        className="relative"
      >
        <input
          className={`w-full rounded-[0.75rem] border bg-white/80 px-4 py-2.5 text-sm text-foreground outline-none backdrop-blur-sm transition-all duration-200 placeholder:text-gray-400 focus:border-primary/50 focus:ring-2 focus:ring-primary/20 dark:bg-gray-800/80 dark:placeholder:text-gray-500 ${error ? 'border-red-500' : 'border-gray-200 dark:border-gray-700'}`}
          {...props}
        />
        {error && (
          <motion.p
            initial={{ opacity: 0, y: -4 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-1 text-xs text-red-500"
          >
            {error}
          </motion.p>
        )}
      </motion.div>
    </div>
  );
}
