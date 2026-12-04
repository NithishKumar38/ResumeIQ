import { useState, useEffect } from 'react';
import { getAnalysisHistory } from '../services/analysisService';
import Loader from '../components/common/Loader';

export default function AnalysisHistory() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [userId] = useState('00000000-0000-0000-0000-000000000001');

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const data = await getAnalysisHistory(userId);
        setHistory(data);
      } catch (err) {
        console.error('Failed to load history', err);
      } finally {
        setLoading(false);
      }
    };
    loadHistory();
  }, [userId]);

  if (loading) return <Loader message="Loading history..." />;

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
      <h1 className="text-2xl font-bold text-slate-900 mb-6">Analysis History</h1>
      {history.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-slate-500">No analyses yet. Start by analyzing a resume.</p>
        </div>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="border-b border-slate-200">
                <th className="px-4 py-3 text-sm font-semibold text-slate-600">Resume</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-600">Job</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-600">Score</th>
                <th className="px-4 py-3 text-sm font-semibold text-slate-600">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {history.map((item) => (
                <tr key={item.analysis_id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 text-sm text-slate-700">Resume #{item.resume_id?.slice(-4) || '—'}</td>
                  <td className="px-4 py-3 text-sm text-slate-700">Job #{item.job_id?.slice(-4) || '—'}</td>
                  <td className="px-4 py-3 text-sm font-medium text-slate-900">{item.total_score || 0}/100</td>
                  <td className="px-4 py-3 text-sm text-slate-500">{new Date(item.created_at).toLocaleDateString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}