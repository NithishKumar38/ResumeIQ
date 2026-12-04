export default function ExperienceAnalysis({ experienceData }) {
  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Experience Analysis</h3>
      <div className="space-y-4">
        <div className="p-4 bg-slate-50 rounded border border-slate-200">
          <p className="text-sm text-slate-600">
            Your work experience is evaluated against the job requirements.
            Relevant roles and responsibilities are highlighted above.
          </p>
        </div>
        {experienceData && experienceData.length > 0 ? (
          <ul className="space-y-2">
            {experienceData.map((exp, i) => (
              <li key={i} className="p-3 border rounded-lg bg-slate-50 border-slate-100">
                <p className="font-medium text-slate-900">{exp.job_title || 'Role'} at {exp.company || 'Company'}</p>
                <p className="text-xs text-slate-500 mt-1">Relevance: {exp.relevance_score || 0}%</p>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-slate-500 italic">No experience data available.</p>
        )}
      </div>
    </div>
  );
}