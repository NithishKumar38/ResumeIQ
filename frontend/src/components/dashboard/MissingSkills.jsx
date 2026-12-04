export default function MissingSkills({ missingSkills }) {
  const items = Array.isArray(missingSkills) ? missingSkills : [];
  if (items.length === 0) {
    return (
      <div className="card p-6 text-center">
        <p className="text-green-600 font-semibold">No Missing Skills!</p>
        <p className="text-slate-500 text-sm mt-1">Your resume covers all identified requirements.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Missing Skills & Gap Analysis</h3>
      <div className="space-y-3">
        {items.map((skill, i) => {
          const name = typeof skill === 'string' ? skill : skill.skill;
          const isMandatory = typeof skill === 'object' ? skill.is_mandatory : true;
          return (
            <div key={i} className="p-4 border rounded-lg bg-red-50 border-red-100">
              <div className="flex justify-between items-start mb-1">
                <span className="font-medium text-slate-900">{name}</span>
                <span className={`text-xs font-medium px-2 py-1 rounded-full ${isMandatory ? 'bg-red-100 text-red-700' : 'bg-yellow-100 text-yellow-700'}`}>
                  {isMandatory ? 'Mandatory' : 'Preferred'}
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {typeof skill === 'object' && skill.gap_explanation ? skill.gap_explanation : 'Consider developing this skill to improve your match.'}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}