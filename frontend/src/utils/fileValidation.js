const ALLOWED_EXTENSIONS = ['.pdf', '.docx'];
const ALLOWED_MIME_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
];
const MAX_FILE_SIZE_MB = 10;

export const validateFile = (file) => {
  const errors = [];
  const ext = '.' + file.name.split('.').pop().toLowerCase();

  if (!ALLOWED_EXTENSIONS.includes(ext)) {
    errors.push(`Unsupported file type '${ext}'. Allowed: .pdf, .docx`);
  }

  if (!ALLOWED_MIME_TYPES.includes(file.type)) {
    errors.push(`Unsupported MIME type '${file.type}'.`);
  }

  if (file.size > MAX_FILE_SIZE_MB * 1024 * 1024) {
    errors.push(`File size exceeds ${MAX_FILE_SIZE_MB} MB limit.`);
  }

  return {
    isValid: errors.length === 0,
    errors,
  };
};

export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};