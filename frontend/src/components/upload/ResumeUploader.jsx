import { useState } from 'react';
import { useResumeUpload } from '../../hooks/useResumeUpload';
import { validateFile, formatFileSize } from '../../utils/fileValidation';
import { FileText, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

export default function ResumeUploader({ userId, onResumeUploaded }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const { upload, uploading, progress, phase, elapsed, error, resume, reset } = useResumeUpload();

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (!selectedFile) return;

    const { isValid, errors } = validateFile(selectedFile);
    if (!isValid) {
      errors.forEach((err) => toast.error(err));
      return;
    }

    reset();
    setFile(selectedFile);
    setPreview(URL.createObjectURL(selectedFile));
  };

  const handleUpload = async () => {
    if (!file) return;
    try {
      const result = await upload(file, userId);
      onResumeUploaded?.(result);
    } catch (err) {
      // Error already set by hook
    }
  };

  const removeFile = () => {
    setFile(null);
    setPreview(null);
    reset();
    if (preview) URL.revokeObjectURL(preview);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 text-slate-900 font-medium mb-2">
        <FileText className="w-5 h-5 text-primary-600" />
        <label>Upload Resume (PDF or DOCX)</label>
      </div>

      {file ? (
        <div className="card flex items-center justify-between p-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-slate-100 rounded-lg flex items-center justify-center text-slate-500">
              {file.name.endsWith('.pdf') ? (
                <FileText className="w-5 h-5" />
              ) : null}
            </div>
            <div>
              <p className="font-medium text-slate-900">{file.name}</p>
              <p className="text-xs text-slate-500">{formatFileSize(file.size)}</p>
            </div>
          </div>
          <button
            onClick={removeFile}
            className="text-slate-400 hover:text-red-500"
          >
            Remove
          </button>
        </div>
      ) : (
        <div
          className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:border-primary-300 hover:bg-primary-50 transition-colors"
        >
          <input
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            onChange={handleFileChange}
          />
          <button
            onClick={() => document.querySelector('input[type=file]').click()}
            className="flex flex-col items-center gap-2 text-slate-600 hover:text-primary-600"
          >
            <FileText className="w-8 h-8 text-slate-400" />
            <span className="text-sm font-medium">Click to upload or drag and drop</span>
          </button>
        </div>
      )}

      {error && (
        <div className="flex items-center gap-2 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          <AlertCircle className="w-4 h-4" />
          {error}
        </div>
      )}

      {file && !uploading && !resume && (
        <button
          onClick={handleUpload}
          disabled={uploading}
          className="btn-primary w-full"
        >
          Process Resume
        </button>
      )}

      {file && resume && !uploading && (
        <p className="text-sm text-green-700 bg-green-50 border border-green-200 rounded-lg px-4 py-3">
          Resume uploaded and parsed successfully.
        </p>
      )}

      {uploading && (
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-slate-500">
              {phase === 'processing'
                ? 'Processing on the server'
                : phase === 'uploading'
                  ? 'Uploading'
                  : 'Processing'}
            </span>
            <span className="text-primary-600 font-medium">
              {phase === 'processing' ? `${elapsed}s` : `${progress}%`}
            </span>
          </div>
          <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
            {phase === 'processing' ? (
              <div className="bg-primary-600 h-2 w-full animate-pulse" />
            ) : (
              <div
                className="bg-primary-600 h-2 rounded-full transition-all"
                style={{ width: `${progress}%` }}
              />
            )}
          </div>
          {phase === 'processing' && elapsed >= 8 && (
            <p className="text-xs text-slate-500">
              The server is starting up — the first request can take up to a minute.
            </p>
          )}
        </div>
      )}
    </div>
  );
}