export default function ProjectAnalysis({ projectData }) {
  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Project Relevance</h3>
      <div className="space-y-4">
        <div className="p-4 bg-slate-50 rounded border border-slate-200">
          <p className="text-sm text-slate-600">
            Projects are scored for alignment with the job's technical requirements.
          </p>
        </div>
        {projectData && projectData.length > 0 ? (
          <ul className="space-y-2">
            {projectData.map((proj, i) => (
              <li key={i} className="p-3 border rounded-lg bg-slate-50 border-slate-100">
                <p className="font-medium text-slate-900">{proj.project_name || 'Project'}</p>
                <p className="text-xs text-slate-500 mt-1">Relevance: {proj.relevance_score || 0}%</p>
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-slate-500 italic">No project data available.</p>
        )}
      </div>
    </div>
  );
}