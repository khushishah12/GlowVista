import { useState } from 'react';
import api from '../api/client';

function dataUrlToBlob(dataUrl) {
  const parts = dataUrl.split(',');
  const mimeMatch = parts[0].match(/:(.*?);/);
  const mime = mimeMatch ? mimeMatch[1] : 'image/jpeg';
  const bytes = atob(parts[1]);
  const buffer = new ArrayBuffer(bytes.length);
  const view = new Uint8Array(buffer);
  for (let i = 0; i < bytes.length; i++) {
    view[i] = bytes.charCodeAt(i);
  }
  return new Blob([buffer], { type: mime });
}

export function useAnalysis() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const submit = async (imageDataUrl, scores = {}) => {
    setLoading(true);
    setError(null);
    try {
      const blob = dataUrlToBlob(imageDataUrl);
      const form = new FormData();
      form.append('image', blob, `capture_${Date.now()}.jpg`);
      form.append('skinScore', String(scores.skinScore ?? 0));
      form.append('acneScore', String(scores.acneScore ?? 0));
      form.append('darkcircleScore', String(scores.darkcircleScore ?? 0));
      form.append('skinTone', scores.skinTone || 'unknown');
      form.append('notes', scores.notes || 'Captured via webcam');
      const { data } = await api.post('/analyze', form);
      return data;
    } catch (err) {
      const msg = err.response?.data?.error || 'Analysis failed.';
      setError(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const getHistory = async (page = 1, limit = 10) => {
    const { data } = await api.get(`/analyze/history?page=${page}&limit=${limit}`);
    return data;
  };

  const getById = async (id) => {
    const { data } = await api.get(`/analyze/${id}`);
    return data;
  };

  const getProgress = async (days = 30) => {
    const { data } = await api.get(`/analyze/progress?days=${days}`);
    return data;
  };

  const getTrends = async (days = 30) => {
    const { data } = await api.get(`/analyze/trends?days=${days}`);
    return data;
  };

  const getImprovement = async (days = 30) => {
    const { data } = await api.get(`/analyze/improvement?days=${days}`);
    return data;
  };

  const getComparison = async (period1 = 7, period2 = 7) => {
    const { data } = await api.get(`/analyze/compare?period1=${period1}&period2=${period2}`);
    return data;
  };

  const getLatestCompare = async () => {
    const { data } = await api.get('/analyze/latest-compare');
    return data;
  };

  const getAdjacentCompare = async (id) => {
    const { data } = await api.get(`/analyze/adjacent-compare/${id}`);
    return data;
  };

  const analyzeImage = async (imageDataUrl) => {
    setLoading(true);
    setError(null);
    try {
      const blob = dataUrlToBlob(imageDataUrl);
      const form = new FormData();
      form.append('image', blob, `capture_${Date.now()}.jpg`);
      const { data } = await api.post('/analyze/analyze-image', form);
      return data;
    } catch (err) {
      const msg = err.response?.data?.error || 'Analysis failed.';
      setError(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const getPdf = async (id) => {
    const { data } = await api.get(`/analyze/${id}/pdf`, { responseType: 'blob' });
    return data;
  };

  return { loading, error, submit, analyzeImage, getHistory, getById, getProgress, getTrends, getImprovement, getComparison, getLatestCompare, getAdjacentCompare, getPdf };
}
