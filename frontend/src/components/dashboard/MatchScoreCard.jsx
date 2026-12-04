import { formatScore, getScoreColor, getScoreLabel } from '../../utils/formatScore';
import { CheckCircle, XCircle, MinusCircle } from 'lucide-react';

export default function MatchScoreCard({ score }) {
  const s = formatScore(score);
  const colorClass = getScoreColor(s);
  const label = getScoreLabel(s);

  const getIcon = () => {
    if (s >= 60) return <CheckCircle className="w-8 h-8 text-green-500" />;
    if (s >= 40) return <MinusCircle className="w-8 h-8 text-yellow-500" />;
    return <XCircle className="w-8 h-8 text-red-500" />;
  };

  return (
    <div className={`card text-center ${colorClass}`}>
      <div className="flex items-center justify-center gap-4 mb-4">
        <div className="text-4xl font-bold text-slate-900">{s}</div>
        <span className="text-xs font-medium opacity-80">/ 100</span>
      </div>
      <div className="flex items-center justify-center gap-2 mb-4">
        {getIcon()}
        <span className="font-semibold">{label}</span>
      </div>
    </div>
  );
}