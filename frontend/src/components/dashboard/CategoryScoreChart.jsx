import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

export default function CategoryScoreChart({ categoryScores }) {
  const categories = [
    { key: 'technical_skills', label: 'Technical Skills', color: '#0ea5e9' },
    { key: 'experience', label: 'Experience', color: '#0284c7' },
    { key: 'education', label: 'Education', color: '#0c4a6e' },
    { key: 'projects', label: 'Projects', color: '#38bdf8' },
    { key: 'job_responsibilities', label: 'Job Responsibilities', color: '#7dd3fc' },
    { key: 'certifications', label: 'Certifications', color: '#bae6fd' },
  ];

  const data = categories.map((cat) => ({
    name: cat.label,
    score: categoryScores?.[cat.key] || 0,
    color: cat.color,
  }));

  return (
    <div className="card">
      <h3 className="mb-4 text-slate-900 font-semibold">Category Score Breakdown</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis domain={[0, 35]} tick={{ fontSize: 12 }} />
            <Tooltip />
            <Bar dataKey="score" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}