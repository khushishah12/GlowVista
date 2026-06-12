import { motion, AnimatePresence } from 'framer-motion';
import { useWebcam } from '../../hooks/useWebcam';

export default function WebcamCapture({ onCapture }) {
  const { videoRef, status, error, start, stop, capture } = useWebcam();

  const handleCapture = () => {
    const dataUrl = capture();
    if (dataUrl && onCapture) onCapture(dataUrl);
  };

  return (
    <div className="mx-auto max-w-lg space-y-5">
      <div
        className="relative overflow-hidden rounded-[1.5rem] bg-black shadow-2xl ring-1 ring-white/10"
        style={{ minHeight: '400px' }}
      >
        <video
          ref={videoRef}
          autoPlay playsInline muted
          className="w-full scale-x-[-1]"
          style={{ display: 'block', minHeight: '400px', objectFit: 'cover' }}
        />

        {status === 'active' && (
          <>
            <div className="absolute inset-0 rounded-[1.5rem] border-[3px] border-transparent"
              style={{
                background: 'linear-gradient(135deg, rgba(139,92,246,0.3), rgba(236,72,153,0.3), rgba(6,182,212,0.3)) border-box',
                WebkitMask: 'linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0)',
                WebkitMaskComposite: 'xor',
                maskComposite: 'exclude',
              }}
            />
            <div className="absolute left-[10%] right-[10%] h-[2px] scan-line"
              style={{ background: 'linear-gradient(90deg, transparent, #8B5CF6, #EC4899, transparent)' }}
            />
            <div className="absolute left-4 top-4 h-6 w-6 border-l-2 border-t-2 border-primary/60 rounded-tl" />
            <div className="absolute right-4 top-4 h-6 w-6 border-r-2 border-t-2 border-secondary/60 rounded-tr" />
            <div className="absolute bottom-4 left-4 h-6 w-6 border-b-2 border-l-2 border-accent/60 rounded-bl" />
            <div className="absolute bottom-4 right-4 h-6 w-6 border-b-2 border-r-2 border-primary/60 rounded-br" />
          </>
        )}

        <AnimatePresence>
          {status === 'idle' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 z-10 flex flex-col items-center justify-center gap-4 bg-gray-900/70 backdrop-blur-sm"
            >
              <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-white/10">
                <svg className="h-10 w-10 text-white/60" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6.827 6.175A2.31 2.31 0 015.186 7.23c-.38.054-.757.112-1.134.175C2.999 7.58 2.25 8.507 2.25 9.574V18a2.25 2.25 0 002.25 2.25h15A2.25 2.25 0 0021.75 18V9.574c0-1.067-.75-1.994-1.802-2.169a47.865 47.865 0 00-1.134-.175 2.31 2.31 0 01-1.64-1.055l-.822-1.316a2.192 2.192 0 00-1.736-1.039 48.774 48.774 0 00-5.232 0 2.192 2.192 0 00-1.736 1.039l-.821 1.316z" />
                </svg>
              </div>
              <p className="text-lg font-medium text-white/80">Camera is off</p>
            </motion.div>
          )}

          {status === 'requesting' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 z-10 flex flex-col items-center justify-center gap-4 bg-gray-900/60"
            >
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ repeat: Infinity, duration: 1.5, ease: 'linear' }}
                className="h-10 w-10 rounded-full border-2 border-primary/30 border-t-white"
              />
              <p className="text-sm text-gray-300">Requesting camera access...</p>
            </motion.div>
          )}

          {status === 'error' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 z-10 flex flex-col items-center justify-center gap-3 bg-gray-900/70 p-6"
            >
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-red-500/20">
                <svg className="h-7 w-7 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
                </svg>
              </div>
              <p className="text-center text-sm text-red-200">{error}</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <AnimatePresence mode="wait">
        {status === 'idle' && (
          <motion.button
            key="start"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.97 }}
            onClick={start}
            className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-[0.75rem] bg-gradient-to-r from-primary to-secondary px-6 py-3.5 text-base font-semibold text-white shadow-lg shadow-primary/25 transition-all hover:shadow-xl hover:shadow-primary/30"
          >
            Start Camera
          </motion.button>
        )}

        {status === 'active' && (
          <motion.div
            key="active"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="flex gap-3"
          >
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.97 }}
              onClick={handleCapture}
              className="flex flex-1 cursor-pointer items-center justify-center gap-2 rounded-[0.75rem] bg-gradient-to-r from-primary to-secondary px-6 py-3.5 text-base font-semibold text-white shadow-lg shadow-primary/25 transition-all hover:shadow-xl hover:shadow-primary/30"
            >
              <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
                <circle cx="12" cy="12" r="10" />
                <circle cx="12" cy="12" r="4" fill="currentColor" />
              </svg>
              Capture Photo
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.97 }}
              onClick={stop}
              className="flex cursor-pointer items-center gap-2 rounded-[0.75rem] bg-white/10 px-5 py-3 text-sm font-medium text-white backdrop-blur-sm transition-all hover:bg-white/20"
            >
              Stop
            </motion.button>
          </motion.div>
        )}

        {status === 'requesting' && (
          <motion.div
            key="requesting"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="flex items-center justify-center gap-2 text-sm text-gray-400"
          >
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
              className="h-4 w-4 rounded-full border-2 border-primary/30 border-t-primary"
            />
            Please allow camera access...
          </motion.div>
        )}

        {status === 'error' && (
          <motion.button
            key="error"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.97 }}
            onClick={start}
            className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-[0.75rem] bg-gradient-to-r from-primary to-secondary px-6 py-3.5 text-base font-semibold text-white shadow-lg shadow-primary/25 transition-all hover:shadow-xl hover:shadow-primary/30"
          >
            Try Again
          </motion.button>
        )}
      </AnimatePresence>
    </div>
  );
}
