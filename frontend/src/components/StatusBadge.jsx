const COLORS = {
  draft: "bg-gray-100 text-gray-700",
  outline_pending: "bg-yellow-100 text-yellow-800",
  outline_review: "bg-blue-100 text-blue-800",
  chapters_in_progress: "bg-indigo-100 text-indigo-800",
  final_review: "bg-purple-100 text-purple-800",
  paused: "bg-red-100 text-red-700",
  compiled: "bg-green-100 text-green-800",

  pending: "bg-gray-100 text-gray-600",
  generating: "bg-yellow-100 text-yellow-800",
  review: "bg-blue-100 text-blue-800",
  approved: "bg-green-100 text-green-800",
  regenerating: "bg-orange-100 text-orange-800",
};

export default function StatusBadge({ status }) {
  const label = (status || "unknown").replace(/_/g, " ");
  const cls = COLORS[status] || "bg-gray-100 text-gray-600";
  return (
    <span
      className={`inline-block px-2.5 py-0.5 rounded-full text-xs font-medium capitalize ${cls}`}
    >
      {label}
    </span>
  );
}
