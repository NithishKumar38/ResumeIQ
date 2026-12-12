import api from './api';

export const uploadResume = async (file, userId, config = {}) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('user_id', userId);
  const response = await api.post('/api/resume/upload', formData, {
    // Let the browser set the multipart boundary itself.
    headers: { 'Content-Type': undefined },
    ...config,
  });
  return response.data;
};

export const getResume = async (resumeId) => {
  const response = await api.get(`/api/resume/${resumeId}`);
  return response.data;
};

export const deleteResume = async (resumeId) => {
  const response = await api.delete(`/api/resume/${resumeId}`);
  return response.data;
};
