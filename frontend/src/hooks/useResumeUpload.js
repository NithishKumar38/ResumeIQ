import { useState } from 'react';
import { uploadResume } from '../services/resumeService';

export const useResumeUpload = () => {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState(null);
  const [resume, setResume] = useState(null);

  const upload = async (file, userId) => {
    setUploading(true);
    setError(null);
    try {
      // Simulate progress updates
      const interval = setInterval(() => {
        setProgress((p) => (p >= 90 ? p : p + 10));
      }, 200);

      const result = await uploadResume(file, userId);
      clearInterval(interval);
      setProgress(100);
      setResume(result);
      return result;
    } catch (err) {
      setError(err.message || 'Upload failed');
      throw err;
    } finally {
      setUploading(false);
    }
  };

  return { upload, uploading, progress, error, resume };
};