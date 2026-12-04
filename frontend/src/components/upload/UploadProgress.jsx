export default function UploadProgress({ progress }) {
  return (
    <div className="space-y-2">
      <div className="flex justify-between text-sm">
        <span className="text-slate-500">Upload Progress</span>
        <span className="text-primary-600 font-medium">{progress}%</span>
      </div>
      <div className="w-full bg-slate-200 rounded-full h-2">
        <div className="bg-primary-600 h-2 rounded-full" style={{ width: `${progress}%` }} />
      </div>
    </div>
  );
}