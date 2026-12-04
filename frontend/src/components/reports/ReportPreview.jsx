export default function ReportPreview({ analysis }) {
  if (!analysis) return null;
  return (
    <div className="card p-6 max-h-[60vh] overflow-y-auto">
      <h2 className="text-xl font-bold text-slate-900 mb-4">Analysis Report</h2>
      <p className="text-slate-600 text-sm mb-6">
        Analysis ID: {analysis.analysis_id || analysis.id} | Score: {analysis.total_score || 0}/100
      </p>
      <div className="space-y-4">
        <div>
          <h4 className="font-semibold mb-2">Matched Skills</h4>
          <ul className="list-disc list-inside text-sm text-slate-700">
            {(analysis.matched_skills || []).map((s, i) => (
              <li key={i}>{typeof s === 'string' ? s : s.skill}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-semibold mb-2">Missing Skills</h4>
          <ul className="list-disc list-inside text-sm text-slate-700">
            {(analysis.missing_skills || []).map((s, i) => (
              <li key={i}>{typeof s === 'string' ? s : s.skill}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-semibold mb-2">Suggestions</h4>
          <ul className="list-disc list-inside text-sm text-slate-700">
            {(analysis.suggestions || []).map((s, i) => (
              <li key={i}>{typeof s === 'string' ? s : s.problem_identified}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}