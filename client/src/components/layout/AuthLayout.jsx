import { Outlet, Navigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../../hooks/useAuth';

export default function AuthLayout() {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (user) return <Navigate to="/" replace />;

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-surface px-4">
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute inset-0 bg-grid" />
        <div className="absolute inset-0 bg-glow" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
        className="relative z-10 w-full max-w-md"
      >
        <div className="mb-8 text-center">
          <motion.div
            initial={{ scale: 0.8 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.1, type: 'spring', stiffness: 300 }}
            className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-secondary text-xl font-bold text-white shadow-lg shadow-primary/25"
          >
            G
          </motion.div>
          <h1 className="text-2xl font-bold">
            <span className="text-gradient">GlowVista</span>
          </h1>
          <p className="mt-1 text-sm text-gray-400 dark:text-gray-500">Your personal skin analysis companion</p>
        </div>

        <div className="rounded-[1.5rem] border border-white/50 bg-white/70 p-8 shadow-[0_16px_48px_rgba(0,0,0,0.08)] backdrop-blur-2xl dark:border-gray-800/50 dark:bg-gray-900/70">
          <Outlet />
        </div>

        <p className="mt-6 text-center text-xs text-gray-400 dark:text-gray-600">
          &copy; 2026 GlowVista. All rights reserved.
        </p>
      </motion.div>
    </div>
  );
}
