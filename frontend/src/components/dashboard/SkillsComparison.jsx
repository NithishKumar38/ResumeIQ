export default function SkillsComparison({ matched, missing, related }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div className="card">
        <h3 className="flex items-center gap-2 mb-4 text-green-700 font-semibold">
          <span className="w-2 h-2 rounded-full bg-green-500 inline-block" /> Matched Skills ({matched?.length || 0})
        </h3>
        <ul className="space-y-2 text-sm">
          {(matched || []).map((skill, i) => (
            <li key={i} className="flex items-center gap-2 p-2 bg-green-50 rounded border border-green-100">
              <span className="text-green-600">✓</span>
              <span className="text-slate-700">{skill}</span>
            </li>
          ))}
          {(matched?.length || 0) === 0 && <li className="text-slate-400 text-xs italic">No direct matches</li>}
        </ul>
      </div>

      <div className="card">
        <h3 className="flex items-center gap-2 mb-4 text-red-700 font-semibold">
          <span className="w-2 h-2 rounded-full bg-red-500 inline-block" /> Missing Skills ({missing?.length || 0})
        </h3>
        <ul className="space-y-2 text-sm">
          {(missing || []).map((skill, i) => (
            <li key={i} className="flex items-center gap-2 p-2 bg-red-50 rounded border border-red-100">
              <span className="text-red-600">✗</span>
              <span className="text-slate-700">{typeof skill === 'string' ? skill : skill.skill}</span>
            </li>
          ))}
          {(missing?.length || 0) === 0 && <li className="text-slate-400 text-xs italic">No missing skills</li>}
        </ul>
      </div>

      <div className="card">
        <h3 className="flex items-center gap-2 mb-4 text-yellow-700 font-semibold">
          <span className="w-2 h-2 rounded-full bg-yellow-500 inline-block" /> Related Skills ({related?.length || 0})
        </h3>
        <ul className="space-y-2 text-sm">
          {(related || []).map((skill, i) => (
            <li key={i} className="flex items-center gap-2 p-2 bg-yellow-50 rounded border border-yellow-100">
              <span className="text-yellow-600">~</span>
              <span className="text-slate-700">{typeof skill === 'string' ? skill : skill.skill}</span>
            </li>
          ))}
          {(related?.length || 0) === 0 && <li className="text-slate-400 text-xs italic">No related skills</li>}
        </ul>
      </div>
    </div>
  );
}