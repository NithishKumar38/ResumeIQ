export default function ImprovementSuggestions({ suggestions }) {
  const items = Array.isArray(suggestions) ? suggestions : [];
  if (items.length === 0) {
    return (
      <div className="card p-6 text-center">
        <p className="text-slate-500 text-sm">No improvement suggestions available.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Resume Improvement Suggestions</h3>
      <div className="space-y-4">
        {items.map((suggestion, i) => (
          <div key={i} className="p-4 border rounded-lg bg-blue-50 border-blue-100">
            <div className="flex justify-between items-start mb-2">
              <span className="text-xs font-medium bg-blue-100 text-blue-700 px-2 py-1 rounded">Suggestion {i + 1}</span>
            </div>
            <p className="text-sm text-slate-700 mb-1"><span className="font-medium text-slate-900">Problem:</span> {suggestion.problem_identified}</p>
            {suggestion.current_content && (
              <p className="text-xs text-slate-500 mb-1"><span className="font-medium">Current:</span> {suggestion.current_content}</p>
            )}
            <p className="text-sm text-slate-700 mb-1"><span className="font-medium text-slate-900">Suggested:</span> {suggestion.suggested_improvement}</p>
            <p className="text-xs text-slate-500"><span className="font-medium">Why:</span> {suggestion.reason}</p>
          </div>
        ))}
      </div>
    </div>
  );
}