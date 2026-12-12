import { useRef, useState } from 'react';
import { useResumeUpload } from '../hooks/useResumeUpload';
import { useAnalysis } from '../hooks/useAnalysis';
import ResumeUploader from '../components/upload/ResumeUploader';
import JobDescriptionInput from '../components/upload/JobDescriptionInput';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import api from '../services/api';

export default function AnalyzeResume() {
  const navigate = useNavigate();
  const [userId] = useState('00000000-0000-0000-0000-000000000001');
  const [resumeResult, setResumeResult] = useState(null);
  const [jobResult, setJobResult] = useState(null);
  const [uploadingJobFile, setUploadingJobFile] = useState(false);
  const [polling, setPolling] = useState(false);
  const [pollProgress, setPollProgress] = useState(0);
  const [pollStage, setPollStage] = useState(null);
  const { analyze, analyzing, error } = useAnalysis();
  // Guards against duplicate submissions from a fast double click or a
  // replayed click before React re-renders the disabled button.
  const submitInFlight = useRef(false);

  const handleJobFileUpload = async (file, fileName) => {
    setUploadingJobFile(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('user_id', userId);

      const response = await api.post('/api/job-description/upload', formData, {
        headers: { 'Content-Type': undefined },
      });

      setJobResult(response.data);
      return response.data;
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to upload job description');
      console.error('Job description upload error:', err);
      return null;
    } finally {
      setUploadingJobFile(false);
    }
  };

  const handleAnalyze = async () => {
    if (submitInFlight.current) return;
    submitInFlight.current = true;

    const releaseGuard = () => {
      submitInFlight.current = false;
    };

    if (!resumeResult) {
      releaseGuard();
      toast.error('Please upload a resume first');
      return;
    }

    // If job result is a file object (not yet uploaded to backend), upload it first
    let finalJobResult = jobResult;
    if (jobResult && jobResult.file) {
      const uploaded = await handleJobFileUpload(jobResult.file, jobResult.fileName);
      if (!uploaded) {
        releaseGuard();
        toast.error('Failed to process job description file');
        return;
      }
      finalJobResult = uploaded;
    }

    if (!finalJobResult || !finalJobResult.job_id) {
      releaseGuard();
      toast.error('Please provide a job description');
      return;
    }

    try {
      // Start analysis (returns immediately with processing status)
      const result = await analyze(
        resumeResult.resume_id,
        finalJobResult.job_id,
        userId
      );

      if (result.status === 'processing') {
        // Start polling for completion
        setPolling(true);
        setPollProgress(0);
        await pollForAnalysis(result.analysis_id);
      }
    } catch (err) {
      // Error handled by hook
      toast.error(err.response?.data?.detail || 'Analysis failed');
    } finally {
      releaseGuard();
    }
  };

  const pollForAnalysis = async (analysisId) => {
    const maxAttempts = 60; // Poll for up to 5 minutes (5 seconds * 60)
    let consecutiveErrors = 0;
    for (let i = 0; i < maxAttempts; i++) {
      setPollProgress(Math.round(((i + 1) / maxAttempts) * 100));
      try {
        const status = await api.get(`/api/analysis/${analysisId}/status`);
        consecutiveErrors = 0;
        setPollStage(status.data.stage || null);
        if (status.data.status === 'completed') {
          setPolling(false);
          setPollProgress(100);
          navigate(`/dashboard/${analysisId}`);
          return;
        } else if (status.data.status === 'failed') {
          setPolling(false);
          setPollProgress(0);
          setPollStage(null);
          toast.error(status.data.error || 'Analysis failed');
          return;
        }
        // Still processing, wait 5 seconds before next poll
        await new Promise((resolve) => setTimeout(resolve, 5000));
      } catch (err) {
        consecutiveErrors += 1;
        console.error('Polling error:', err);
        if (consecutiveErrors >= 5) {
          setPolling(false);
          setPollProgress(0);
          setPollStage(null);
          toast.error('Lost connection to the analysis service. Please try again.');
          return;
        }
        await new Promise((resolve) => setTimeout(resolve, 5000));
      }
    }
    setPolling(false);
    setPollProgress(0);
    setPollStage(null);
    toast.error('Analysis timed out. Please try again.');
  };

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900">Analyze Resume</h1>
        <p className="text-slate-600 mt-1">Upload your resume and a job description to get started.</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        <div className="space-y-6">
          <ResumeUploader userId={userId} onResumeUploaded={setResumeResult} />
        </div>
        <div className="space-y-6">
          <JobDescriptionInput
            userId={userId}
            onJobDescriptionReady={(data) => {
              if (data.file) {
                // File upload - store locally, will be uploaded to backend on analyze
                setJobResult(data);
              } else {
                // Text submission - data already has job_id from backend
                setJobResult(data);
              }
            }}
          />
        </div>
      </div>

      {(resumeResult || jobResult) && (
        <div className="mt-8 card p-6">
          <h3 className="mb-4 text-slate-900 font-semibold">Ready to Analyze</h3>
          <div className="flex items-center justify-between p-4 bg-slate-50 rounded border border-slate-200">
            <div>
              <p className="text-sm text-slate-500">Resume</p>
              <p className="font-medium">{resumeResult?.file_name || 'Pending'}</p>
            </div>
            <div>
              <p className="text-sm text-slate-500">Job Description</p>
              <p className="font-medium">{jobResult?.job_title || jobResult?.fileName || 'Pending'}</p>
            </div>
          </div>
          <button
            onClick={handleAnalyze}
            disabled={
              analyzing ||
              uploadingJobFile ||
              polling ||
              !resumeResult ||
              !jobResult
            }
            className="btn-primary w-full"
          >
            {polling ? (
              <>
                Analyzing... {pollProgress}%
              </>
            ) : analyzing ? (
              'Starting Analysis...'
            ) : uploadingJobFile ? (
              'Processing Job Description...'
            ) : (
              'Analyze Resume'
            )}
          </button>
        </div>
      )}

      {polling && (
        <div className="mt-6 card p-6 text-center">
          <p className="text-slate-600 mb-4">Analysis is running in the background...</p>
          <div className="w-full bg-slate-200 rounded-full h-3">
            <div
              className="bg-primary-600 h-3 rounded-full transition-all duration-500"
              style={{ width: `${pollProgress}%` }}
            />
          </div>
          <p className="text-sm text-slate-500 mt-3">
            {pollStage ? `Current step: ${pollStage.replace(/_/g, ' ')}` : 'This may take a few minutes. You will be redirected to results automatically.'}
          </p>
        </div>
      )}

      {error && <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">{error}</div>}
    </div>
  );
}