import { useState } from 'react';
import { triggerReportDownload } from '../../services/reportService';
import { Download } from 'lucide-react';
import toast from 'react-hot-toast';

export default function DownloadReport({ analysisId }) {
  const [downloading, setDownloading] = useState(false);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await triggerReportDownload(analysisId);
      toast.success('Report downloaded successfully');
    } catch (err) {
      toast.error(err.message || 'Download failed');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <button
      onClick={handleDownload}
      disabled={downloading}
      className="flex items-center gap-2 btn-primary"
    >
      {downloading ? (
        <Download className="w-4 h-4 animate-spin" />
      ) : (
        <Download className="w-4 h-4" />
      )}
      {downloading ? 'Preparing...' : 'Download Report'}
    </button>
  );
}