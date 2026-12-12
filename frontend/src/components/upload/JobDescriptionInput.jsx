import { useState } from 'react';
import { FileText, AlertCircle } from 'lucide-react';
import { validateFile, formatFileSize } from '../../utils/fileValidation';
import api from '../../services/api';
import toast from 'react-hot-toast';

export default function JobDescriptionInput({ userId, onJobDescriptionReady }) {
  const [text, setText] = useState('');
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [jobTitle, setJobTitle] = useState('');
  const [processing, setProcessing] = useState(false);

  const handleTextChange = (e) => {
    setText(e.target.value);
  };

  const handleJobTitleChange = (e) => {
    setJobTitle(e.target.value);
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (!selectedFile) return;

    const { isValid, errors } = validateFile(selectedFile);
    if (!isValid) {
      errors.forEach((err) => toast.error(err));
      return;
    }

    setFile(selectedFile);
    setPreview(URL.createObjectURL(selectedFile));
  };

  const handleSubmit = async () => {
    if (file) {
      // File upload handled by parent via onJobDescriptionReady
      onJobDescriptionReady?.({ file, fileName: file.name, size: formatFileSize(file.size) });
      return;
    }

    if (!text.trim()) {
      toast.error('Please enter a job description');
      return;
    }

    setProcessing(true);
    try {
      const formData = new FormData();
      formData.append('job_title', jobTitle || 'Untitled Position');
      formData.append('description', text);
      formData.append('user_id', userId);

      const response = await api.post('/api/job-description/text', formData, {
        // Let the browser set the multipart boundary itself.
        headers: { 'Content-Type': undefined },
      });

      const jobData = response.data;
      onJobDescriptionReady?.(jobData);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to submit job description');
      console.error('Job description submission error:', err);
    } finally {
      setProcessing(false);
    }
  };

  const removeFile = () => {
    setFile(null);
    setPreview(null);
    if (preview) URL.revokeObjectURL(preview);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2 text-slate-900 font-medium mb-2">
        <FileText className="w-5 h-5 text-primary-600" />
        <label>Job Description</label>
      </div>

      <div className="space-y-3">
        <input
          type="text"
          placeholder="Job title (e.g., Senior Software Engineer)"
          value={jobTitle}
          onChange={handleJobTitleChange}
          className="input-field"
        />

        <textarea
          value={text}
          onChange={handleTextChange}
          placeholder="Paste the job description here..."
          className="input-field min-h-[150px] resize-y"
          rows={6}
        />

        <div className="flex items-center gap-3">
          <div className="flex-1">
            <input
              type="file"
              accept=".pdf,.docx"
              className="hidden"
              onChange={handleFileChange}
            />
            <button
              onClick={() => document.querySelectorAll('input[type=file]')[1]?.click()}
              className="w-full btn-outline text-sm"
            >
              Or upload PDF/DOCX
            </button>
          </div>
        </div>
      </div>

      {file && (
        <div className="card flex items-center justify-between p-4">
          <div className="flex items-center gap-3">
            <p className="font-medium text-slate-900">{file.name}</p>
            <p className="text-xs text-slate-500">{formatFileSize(file.size)}</p>
          </div>
          <button onClick={removeFile} className="text-slate-400 hover:text-red-500">
            Remove
          </button>
        </div>
      )}

      <button
        onClick={handleSubmit}
        disabled={processing || (!text.trim() && !file)}
        className="btn-primary w-full"
      >
        {processing ? 'Processing...' : file ? 'Process Job Description' : 'Use Job Description'}
      </button>
    </div>
  );
}