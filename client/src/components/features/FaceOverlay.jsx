export default function FaceOverlay({ landmarks, imageWidth, imageHeight }) {
  if (!landmarks) return null;
  const w = 480;
  const h = 360;
  const scaleX = w / imageWidth;
  const scaleY = h / imageHeight;

  const lines = [];
  for (let i = 0; i < landmarks.length; i += 2) {
    if (i + 3 < landmarks.length) {
      const x1 = landmarks[i] * scaleX;
      const y1 = landmarks[i + 1] * scaleY;
      const x2 = landmarks[i + 2] * scaleX;
      const y2 = landmarks[i + 3] * scaleY;
      lines.push({ x1, y1, x2, y2 });
    }
  }

  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="absolute inset-0 h-full w-full">
      {lines.map((l, i) => (
        <line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2}
          stroke="rgba(99,102,241,0.6)" strokeWidth="1" />
      ))}
    </svg>
  );
}
