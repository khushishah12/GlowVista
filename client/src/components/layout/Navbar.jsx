import { Link, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../../hooks/useAuth';
import { useTheme } from '../../hooks/useTheme';

const links = [
  { to: '/', label: 'Dashboard', icon: '\u2302' },
  { to: '/camera', label: 'Camera', icon: '\u25CB' },
  { to: '/progress', label: 'Progress', icon: '\u2197' },
  { to: '/reports', label: 'Reports', icon: '\u2630' },
];

export default function Navbar() {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const { dark, toggle } = useTheme();

  return (
    <nav className="sticky top-0 z-50 border-b border-white/20 bg-white/70 backdrop-blur-2xl dark:border-white/5 dark:bg-gray-950/70">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
        <div className="flex items-center gap-8">
          <Link to="/" className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-secondary text-xs font-bold text-white shadow-lg shadow-primary/25">
              G
            </div>
            <span className="hidden text-lg font-bold tracking-tight sm:block">
              <span className="text-gradient">GlowVista</span>
            </span>
          </Link>

          <div className="hidden items-center gap-1 sm:flex">
            {links.map((l) => {
              const isActive = pathname === l.to;
              return (
                <Link key={l.to} to={l.to} className="relative px-3 py-2">
                  <span className={`relative z-10 text-sm font-medium transition-colors duration-200 ${isActive ? 'text-primary' : 'text-gray-500 hover:text-gray-800 dark:text-gray-400 dark:hover:text-gray-200'}`}>
                    {l.label}
                  </span>
                  {isActive && (
                    <motion.div
                      layoutId="nav-pill"
                      className="absolute inset-0 rounded-lg bg-primary/10"
                      transition={{ type: 'spring', stiffness: 400, damping: 30 }}
                    />
                  )}
                </Link>
              );
            })}
          </div>
        </div>

        <div className="flex items-center gap-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="hidden items-center gap-2 rounded-full bg-gradient-to-r from-primary/10 to-secondary/10 px-3 py-1.5 sm:flex"
          >
            <div className="flex h-6 w-6 items-center justify-center rounded-full bg-gradient-to-br from-primary to-secondary text-[10px] font-bold text-white">
              {user?.username?.[0]?.toUpperCase() || 'U'}
            </div>
            <span className="text-xs font-medium text-gray-600 dark:text-gray-300">{user?.username}</span>
          </motion.div>

          <motion.button
            whileHover={{ scale: 1.1, rotate: dark ? -15 : 15 }}
            whileTap={{ scale: 0.9 }}
            onClick={toggle}
            className="cursor-pointer rounded-lg p-2 text-gray-500 transition-colors hover:bg-gray-100 dark:text-gray-400 dark:hover:bg-gray-800"
            aria-label="Toggle theme"
          >
            <motion.span
              key={dark ? 'moon' : 'sun'}
              initial={{ rotate: -90, opacity: 0 }}
              animate={{ rotate: 0, opacity: 1 }}
              exit={{ rotate: 90, opacity: 0 }}
              transition={{ duration: 0.3 }}
              className="block text-lg leading-none"
            >
              {dark ? '\u263E' : '\u2600'}
            </motion.span>
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.97 }}
            onClick={logout}
            className="cursor-pointer rounded-lg px-3 py-1.5 text-xs font-medium text-gray-500 transition-colors hover:bg-red-50 hover:text-red-600 dark:text-gray-400 dark:hover:bg-red-950/50 dark:hover:text-red-400"
          >
            Logout
          </motion.button>
        </div>
      </div>

      <div className="flex border-t border-white/20 bg-white/50 px-4 py-2 dark:border-white/5 dark:bg-gray-900/50 sm:hidden">
        {links.map((l) => {
          const isActive = pathname === l.to;
          return (
            <Link key={l.to} to={l.to} className={`flex flex-1 flex-col items-center gap-0.5 px-2 py-1 text-xs font-medium transition-colors ${isActive ? 'text-primary' : 'text-gray-400 dark:text-gray-500'}`}>
              <span className="text-lg">{l.icon}</span>
              {l.label}
            </Link>
          );
        })}
        <button onClick={toggle} className="flex flex-1 flex-col items-center gap-0.5 px-2 py-1 text-xs font-medium text-gray-400 dark:text-gray-500" aria-label="Toggle theme">
          <span className="text-lg">{dark ? '\u263E' : '\u2600'}</span>
          {dark ? 'Dark' : 'Light'}
        </button>
      </div>
    </nav>
  );
}
