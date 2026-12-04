import { useState } from 'react';
import { createAnalysis, getAnalysis } from '../services/analysisService';

export const useAnalysis = () => {
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const analyze = async (resumeId, jobId, userId) => {
    setAnalyzing(true);
    setError(null);
    try {
      const resultData = await createAnalysis(resumeId, jobId, userId);
      setResult(resultData);
      return resultData;
    } catch (err) {
      setError(err.message || 'Analysis failed');
      throw err;
    } finally {
      setAnalyzing(false);
    }
  };

  const fetchAnalysis = async (analysisId) => {
    try {
      const data = await getAnalysis(analysisId);
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message || 'Failed to load analysis');
      throw err;
    }
  };

  return { analyze, fetchAnalysis, analyzing, result, error };
};