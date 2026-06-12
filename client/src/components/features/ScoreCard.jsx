import ScoreGauge from '../ui/ScoreGauge';

export default function ScoreCard({ skinScore, acneScore, darkcircleScore, skinTone }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
        <ScoreGauge value={skinScore} label="Skin Health" color="#8B5CF6" />
        <ScoreGauge value={acneScore} label="Acne Control" color="#22C55E" />
        <ScoreGauge value={darkcircleScore} label="Dark Circles" color="#F59E0B" />
      </div>
      {skinTone && (
        <div className="flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary/5 via-secondary/5 to-accent/5 px-4 py-3">
          <span className="text-sm text-gray-500 dark:text-gray-400">Detected skin tone:</span>
          <span className="rounded-full bg-white/80 px-3 py-0.5 text-sm font-semibold capitalize text-foreground shadow-sm dark:bg-gray-800/80">
            {skinTone}
          </span>
        </div>
      )}
    </div>
  );
}
