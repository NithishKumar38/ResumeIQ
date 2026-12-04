import { downloadReport } from './analysisService';

export const triggerReportDownload = async (analysisId, filename = 'resumeiq-analysis-report') => {
  const blob = await downloadReport(analysisId);
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${filename}.pdf`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};