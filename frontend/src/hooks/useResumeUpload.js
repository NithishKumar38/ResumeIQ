import { useState } from 'react';
import { uploadResume } from '../services/resumeService';

// The free Render instance can be asleep, so a request may wait tens of
// seconds before the server even accepts the upload. Track phases explicitly
// instead of faking a progress bar that stops at 90%.
export const useResumeUpload = () => {
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [phase, setPhase] = useState('idle'); // idle | uploading | processing | done
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState(null);
  const [resume, setResume] = useState(null);

  const upload = async (file, userId) => {
    setUploading(true);
    setError(null);
    setProgress(0);
    setPhase('uploading');
    setElapsed(0);
    setResume(null);

    const startedAt = Date.now();
    const ticker = setInterval(() => {
      setElapsed(Math.round((Date.now() - startedAt) / 1000));
    }, 1000);

    try {
      const result = await uploadResume(file, userId, {
        // Give a sleeping instance time to wake up, then fail with a clear
        // message instead of hanging for the global 5-minute timeout.
        timeout: 120000,
        onUploadProgress: (event) => {
          if (!event.total) return;
          const percent = Math.round((event.loaded / event.total) * 100);
          setProgress(percent);
          // Bytes are on the wire; now we wait for the server to parse.
          if (percent >= 100) setPhase('processing');
        },
      });
      setProgress(100);
      setPhase('done');
      setResume(result);
      return result;
    } catch (err) {
      const detail = err.response?.data?.detail;
      let message = detail || err.message || 'Upload failed';
      if (!detail && err.code === 'ECONNABORTED') {
        message =
          'Upload timed out. The server can take up to a minute to wake up — please try again.';
      } else if (!detail && err.message === 'Network Error') {
        message =
          'Could not reach the server. It may be waking up — please try again in a moment.';
      }
      setError(message);
      setPhase('idle');
      throw err;
    } finally {
      clearInterval(ticker);
      setUploading(false);
    }
  };

  const reset = () => {
    setResume(null);
    setProgress(0);
    setPhase('idle');
    setElapsed(0);
    setError(null);
  };

  return { upload, uploading, progress, phase, elapsed, error, resume, reset };
};
