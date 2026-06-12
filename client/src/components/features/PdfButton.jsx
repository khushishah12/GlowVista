import { useState } from 'react';
import { motion } from 'framer-motion';
import { useAnalysis } from '../../hooks/useAnalysis';
import Button from '../ui/Button';

export default function PdfButton({ analysisId }) {
  const { getPdf } = useAnalysis();
  const [loading, setLoading] = useState(false);

  const handleDownload = async () => {
    setLoading(true);
    try {
      const blob = await getPdf(analysisId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `glowvista_report_${analysisId}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert('Failed to generate PDF report.');
    }
    setLoading(false);
  };

  return (
    <Button onClick={handleDownload} loading={loading} variant="outline">
      {loading ? 'Generating...' : 'Download PDF'}
    </Button>
  );
}
