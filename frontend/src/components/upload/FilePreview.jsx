export default function FilePreview({ file, onRemove }) {
  return (
    <div className="card p-4">
      <p className="text-sm text-slate-500">{file.name}</p>
      <button onClick={onRemove} className="text-sm text-red-500 hover:underline">
        Remove
      </button>
    </div>
  );
}