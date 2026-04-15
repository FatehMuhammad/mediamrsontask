export default function OutlineView({ outline }) {
  if (!outline) {
    return (
      <p className="text-gray-400 italic text-sm">No outline generated yet.</p>
    );
  }

  return (
    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
      <pre className="whitespace-pre-wrap text-sm leading-relaxed font-sans text-gray-800">
        {outline}
      </pre>
    </div>
  );
}
