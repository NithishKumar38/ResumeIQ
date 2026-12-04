export default function MatchedSkills({ matchedSkills }) {
  const items = Array.isArray(matchedSkills) ? matchedSkills : [];
  if (items.length === 0) {
    return (
      <div className="card p-6 text-center">
        <p className="text-slate-500 text-sm">No matched skills identified.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Matched Skills</h3>
      <div className="flex flex-wrap gap-2">
        {items.map((skill, i) => {
          const name = typeof skill === 'string' ? skill : skill.skill;
          return (
            <span key={i} className="px-3 py-1.5 bg-green-100 text-green-700 rounded-full text-sm border border-green-200">
              {name}
            </span>
          );
        })}
      </div>
    </div>
  );
}