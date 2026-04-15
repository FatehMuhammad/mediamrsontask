import { useState } from "react";

export default function NotesEditor({ label, initial = "", onSave, saving }) {
  const [value, setValue] = useState(initial);

  return (
    <div className="space-y-2">
      <label className="block text-sm font-medium text-gray-700">{label}</label>
      <textarea
        className="w-full border border-gray-300 rounded-lg p-3 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 min-h-[100px]"
        value={value}
        onChange={(e) => setValue(e.target.value)}
      />
      <button
        disabled={saving || !value.trim()}
        onClick={() => onSave(value.trim())}
        className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {saving ? "Saving..." : "Save Notes"}
      </button>
    </div>
  );
}
