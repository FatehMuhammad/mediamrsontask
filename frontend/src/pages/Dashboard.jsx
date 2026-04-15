import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listBooks, importExcel, createBook } from "../api";
import StatusBadge from "../components/StatusBadge";

export default function Dashboard() {
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newNotes, setNewNotes] = useState("");
  const [creating, setCreating] = useState(false);

  const fetchBooks = async () => {
    setLoading(true);
    try {
      const { data } = await listBooks();
      setBooks(data);
    } catch (err) {
      console.error("Failed to load books", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBooks();
  }, []);

  const handleImport = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      await importExcel(file);
      fetchBooks();
    } catch (err) {
      alert(err.response?.data?.detail || "Import failed");
    }
    e.target.value = "";
  };

  const handleCreate = async () => {
    if (!newTitle.trim()) return;
    setCreating(true);
    try {
      await createBook({
        title: newTitle.trim(),
        notes_on_outline_before: newNotes.trim() || null,
      });
      setNewTitle("");
      setNewNotes("");
      setShowCreate(false);
      fetchBooks();
    } catch (err) {
      alert(err.response?.data?.detail || "Create failed");
    } finally {
      setCreating(false);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Books</h1>
        <div className="flex gap-3">
          <label className="cursor-pointer px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors">
            Import Excel
            <input
              type="file"
              accept=".xlsx"
              className="hidden"
              onChange={handleImport}
            />
          </label>
          <button
            onClick={() => setShowCreate(!showCreate)}
            className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
          >
            + New Book
          </button>
        </div>
      </div>

      {showCreate && (
        <div className="mb-8 bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
          <h2 className="text-lg font-semibold mb-4">Create a New Book</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Title *
              </label>
              <input
                type="text"
                value={newTitle}
                onChange={(e) => setNewTitle(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="e.g. The Future of Renewable Energy"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Notes for Outline (optional)
              </label>
              <textarea
                value={newNotes}
                onChange={(e) => setNewNotes(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm min-h-[80px] focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="Guidance for the AI when generating the outline..."
              />
            </div>
            <button
              disabled={creating || !newTitle.trim()}
              onClick={handleCreate}
              className="px-5 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
            >
              {creating ? "Creating..." : "Create Book"}
            </button>
          </div>
        </div>
      )}

      {loading ? (
        <p className="text-gray-500">Loading...</p>
      ) : books.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <p className="text-lg">No books yet.</p>
          <p className="text-sm mt-1">
            Create one or import from an Excel file.
          </p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {books.map((book) => (
            <Link
              key={book.id}
              to={`/books/${book.id}`}
              className="block bg-white border border-gray-200 rounded-xl p-5 hover:shadow-md transition-shadow"
            >
              <h3 className="font-semibold text-gray-900 mb-2 line-clamp-2">
                {book.title}
              </h3>
              <StatusBadge status={book.book_output_status} />
              <p className="text-xs text-gray-400 mt-3">
                {new Date(book.created_at).toLocaleDateString()}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
