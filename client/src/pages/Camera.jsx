import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import WebcamCapture from '../components/features/WebcamCapture';
import ScoreCard from '../components/features/ScoreCard';
import PdfButton from '../components/features/PdfButton';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Spinner from '../components/ui/Spinner';
import { useAnalysis } from '../hooks/useAnalysis';

export default function Camera() {
  const navigate = useNavigate();
  const { analyzeImage, submit } = useAnalysis();

  const [phase, setPhase] = useState('capture');
  const [capturedUrl, setCapturedUrl] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [analysisError, setAnalysisError] = useState(null);
  const [analysisId, setAnalysisId] = useState(null);
  const [lastResult, setLastResult] = useState(null);

  const handleCapture = useCallback((dataUrl) => {
    setCapturedUrl(dataUrl);
    setPhase('preview');
  }, []);

  const handleRetake = useCallback(() => {
    setCapturedUrl(null);
    setPhase('capture');
    setAnalysisError(null);
    setLastResult(null);
    setAnalysisId(null);
  }, []);

  const handleAnalyze = useCallback(async () => {
    if (!capturedUrl) return;
    setAnalyzing(true);
    setAnalysisError(null);

    try {
      const result = await analyzeImage(capturedUrl);

      if (result.error) {
        setAnalysisError(result.error);
        setPhase('preview');
        return;
      }

        const scores = {
          skinScore: result.skin_score,
          acneScore: result.acne_score,
          darkcircleScore: result.dark_circle_score,
          skinTone: result.skin_tone,
          notes: 'AI analysis via webcam',
        };

        setLastResult({
          skinScore: result.skin_score || 0,
          acneScore: result.acne_score || 0,
          darkcircleScore: result.dark_circle_score || 0,
        skinTone: result.skin_tone || 'unknown',
        date: new Date().toISOString().slice(0, 10),
      });

      setSaving(true);
      try {
        const saved = await submit(capturedUrl, scores);
        setAnalysisId(saved?.id || null);
        setLastResult((prev) => ({ ...prev, id: saved?.id }));
      } catch {
        setAnalysisId(null);
      }
      setSaving(false);
      setPhase('result');
    } catch (err) {
      setAnalysisError(err.response?.data?.error || 'Analysis failed. Please try again.');
      setPhase('preview');
    } finally {
      setAnalyzing(false);
    }
  }, [capturedUrl, analyzeImage, submit]);

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-2xl font-bold text-foreground">Live Capture</h1>
          <p className="mt-1 text-sm text-gray-400">Take a photo for AI skin analysis</p>
        </div>
      </motion.div>

      <AnimatePresence mode="wait">
        {phase === 'capture' && (
          <motion.div
            key="capture"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <Card glass className="!p-4 sm:!p-6">
              <WebcamCapture onCapture={handleCapture} />
            </Card>
          </motion.div>
        )}

        {phase === 'preview' && capturedUrl && (
          <motion.div
            key="preview"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-5"
          >
            <Card glass className="!p-4 sm:!p-6">
              <h2 className="mb-4 text-center text-lg font-semibold text-gray-800 dark:text-gray-200">Review Photo</h2>
              <div className="mx-auto max-w-lg overflow-hidden rounded-[1.25rem] shadow-2xl ring-1 ring-white/10">
                <img src={capturedUrl} alt="Captured selfie" className="w-full" />
              </div>
            </Card>

            {analysisError && (
              <motion.div
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                className="rounded-xl border border-red-100 bg-red-50/80 px-4 py-3 text-sm text-red-600 backdrop-blur-sm dark:border-red-900/50 dark:bg-red-950/30 dark:text-red-400"
              >
                {analysisError}
              </motion.div>
            )}

            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.15 }}
              className="flex items-center justify-center gap-4"
            >
              <Button variant="secondary" onClick={handleRetake}>Retake Photo</Button>
              <Button onClick={handleAnalyze} loading={analyzing} className="px-8 py-3">
                {analyzing ? 'Analyzing...' : 'Analyze Skin'}
              </Button>
            </motion.div>
          </motion.div>
        )}

        {phase === 'result' && lastResult && (
          <motion.div
            key="result"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-6"
          >
            <Card glass className="!p-4 sm:!p-6">
              <div className="mb-4 flex items-center justify-center gap-2">
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: 'spring', stiffness: 300 }}
                  className="flex h-8 w-8 items-center justify-center rounded-full bg-green-100 dark:bg-green-950/50"
                >
                  <svg className="h-4 w-4 text-green-600 dark:text-green-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={3}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
                  </svg>
                </motion.div>
                <h2 className="text-lg font-semibold text-gray-800 dark:text-gray-200">Analysis Complete</h2>
              </div>
              {saving && (
                <p className="mb-3 text-center text-xs text-gray-400">Saving results...</p>
              )}
              <div className="mx-auto mb-6 max-w-sm overflow-hidden rounded-[1.25rem] shadow-2xl ring-1 ring-white/10">
                <img src={capturedUrl} alt="Analyzed" className="w-full" />
              </div>
              <ScoreCard
                skinScore={lastResult.skinScore}
                acneScore={lastResult.acneScore}
                darkcircleScore={lastResult.darkcircleScore}
                skinTone={lastResult.skinTone}
              />
            </Card>

            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="flex flex-col items-center gap-3 sm:flex-row sm:justify-center"
            >
              <Button variant="secondary" onClick={handleRetake}>Take Another</Button>
              <Button onClick={() => navigate('/progress')}>View Progress</Button>
              {analysisId && (
                <>
                  <Button variant="secondary" onClick={() => navigate(`/analysis/${analysisId}`)}>
                    View Details
                  </Button>
                  <PdfButton analysisId={analysisId} />
                </>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
