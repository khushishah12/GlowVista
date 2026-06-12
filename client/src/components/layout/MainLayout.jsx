import { Outlet, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import Navbar from './Navbar';
import PageTransition from '../ui/PageTransition';

export default function MainLayout() {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-surface dark:bg-gray-950">
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute inset-0 bg-grid" />
        <div className="absolute inset-0 bg-glow" />
      </div>
      <Navbar />
      <main className="relative mx-auto max-w-6xl px-4 py-6 sm:px-6 sm:py-8">
        <AnimatePresence mode="wait">
          <PageTransition key={location.pathname}>
            <Outlet />
          </PageTransition>
        </AnimatePresence>
      </main>
    </div>
  );
}
