import api from './api';

export const createAnalysis = async (resumeId, jobId, userId) => {
  const response = await api.post('/api/analysis/create', null, {
    params: { resume_id: resumeId, job_id: jobId, user_id: userId },
  });
  return response.data;
};

export const getAnalysisStatus = async (analysisId) => {
  const response = await api.get(`/api/analysis/${analysisId}/status`);
  return response.data;
};

export const getAnalysis = async (analysisId) => {
  const response = await api.get(`/api/analysis/${analysisId}`);
  return response.data;
};

export const getAnalysisHistory = async (userId) => {
  const response = await api.get('/api/history', { params: { user_id: userId } });
  return response.data;
};

export const deleteAnalysis = async (analysisId) => {
  const response = await api.delete(`/api/analysis/${analysisId}`);
  return response.data;
};

export const downloadReport = async (analysisId) => {
  const response = await api.get(`/api/reports/${analysisId}/pdf`, {
    responseType: 'blob',
  });
  return response.data;
};