export const formatScore = (score) => {
  const num = Math.round(Number(score) || 0);
  return num > 100 ? 100 : num < 0 ? 0 : num;
};

export const getScoreColor = (score) => {
  const s = formatScore(score);
  if (s >= 80) return 'text-green-600 bg-green-50 border-green-200';
  if (s >= 60) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
  if (s >= 40) return 'text-orange-600 bg-orange-50 border-orange-200';
  return 'text-red-600 bg-red-50 border-red-200';
};

export const getScoreLabel = (score) => {
  const s = formatScore(score);
  if (s >= 80) return 'Excellent Match';
  if (s >= 60) return 'Good Match';
  if (s >= 40) return 'Partial Match';
  return 'Low Match';
};