import { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import {
  getBook,
  updateBook,
  generateOutline,
  regenerateOutline,
  approveOutline,
  listChapters,
  generateNextChapter,
  compileBook,
} from "../api";
import StatusBadge from "../components/StatusBadge";
import NotesEditor from "../components/NotesEditor";
import OutlineView from "../components/OutlineView";

export default function BookDetail() {
  const { bookId } = useParams();
  const [book, setBook] = useState(null);
  const [chapters, setChapters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [bRes, cRes] = await Promise.all([
        getBook(bookId),
        listChapters(bookId),
      ]);
      setBook(bRes.data);
      setChapters(cRes.data);
    } catch {
      setMsg("Failed to load book.");
    } finally {
      setLoading(false);
    }
  }, [bookId]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const act = async (fn, ...args) => {
    setBusy(true);
    setMsg("");
    try {
      const { data } = await fn(...args);
      setMsg(data.message || "Done.");
      await refresh();
    } catch (err) {
      setMsg(err.response?.data?.detail || "Action failed.");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <p className="text-gray-500">Loading...</p>;
  if (!book) return <p className="text-red-500">Book not found.</p>;

  const isOutlinePhase = ["draft", "outline_pending", "outline_review", "paused"].includes(book.book_output_status);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <Link to="/" className="text-sm text-indigo-600 hover:underline">
          &larr; All Books
        </Link>
        <h1 className="text-2xl font-bold mt-2">{book.title}</h1>
        <StatusBadge status={book.book_output_status} />
      </div>

      {msg && (
        <div className="bg-blue-50 border border-blue-200 text-blue-800 text-sm rounded-lg p-3">
          {msg}
        </div>
      )}

      {/* ---- Outline Section ---- */}
      <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
        <h2 className="text-lg font-semibold mb-4">Outline</h2>

        {!book.outline && isOutlinePhase && (
          <div className="space-y-4">
            <NotesEditor
              label="Notes before outline generation"
              initial={book.notes_on_outline_before || ""}
              saving={busy}
              onSave={(v) =>
                act(updateBook, bookId, {
                  notes_on_outline_before: v,
                  status_outline_notes: "no_notes_needed",
                })
              }
            />
            <button
              disabled={busy || !book.notes_on_outline_before}
              onClick={() => act(generateOutline, bookId)}
              className="px-5 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
            >
              {busy ? "Generating..." : "Generate Outline"}
            </button>
          </div>
        )}

        {book.outline && (
          <>
            <OutlineView outline={book.outline} />

            {book.book_output_status === "outline_review" && (
              <div className="mt-6 space-y-4">
                <NotesEditor
                  label="Post-outline revision notes (optional)"
                  initial={book.notes_on_outline_after || ""}
                  saving={busy}
                  onSave={(v) =>
                    act(updateBook, bookId, { notes_on_outline_after: v })
                  }
                />
                <div className="flex gap-3">
                  <button
                    disabled={busy || !book.notes_on_outline_after}
                    onClick={() => act(regenerateOutline, bookId)}
                    className="px-4 py-2 border border-indigo-600 text-indigo-600 text-sm font-medium rounded-lg hover:bg-indigo-50 disabled:opacity-50 transition-colors"
                  >
                    Regenerate Outline
                  </button>
                  <button
                    disabled={busy}
                    onClick={() => act(approveOutline, bookId)}
                    className="px-4 py-2 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
                  >
                    Approve Outline
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </section>

      {/* ---- Chapters Section ---- */}
      {["chapters_in_progress", "final_review", "compiled"].includes(book.book_output_status) && (
        <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Chapters</h2>
            {book.book_output_status === "chapters_in_progress" && (
              <button
                disabled={busy}
                onClick={() => act(generateNextChapter, bookId)}
                className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
              >
                Generate Next Chapter
              </button>
            )}
          </div>

          {chapters.length === 0 ? (
            <p className="text-gray-400 text-sm italic">No chapters yet.</p>
          ) : (
            <div className="divide-y divide-gray-100">
              {chapters.map((ch) => (
                <Link
                  key={ch.id}
                  to={`/chapters/${ch.id}`}
                  className="flex items-center justify-between py-3 hover:bg-gray-50 px-2 rounded transition-colors"
                >
                  <span className="text-sm font-medium text-gray-800">
                    Ch. {ch.chapter_number}: {ch.title || "Untitled"}
                  </span>
                  <StatusBadge status={ch.status} />
                </Link>
              ))}
            </div>
          )}
        </section>
      )}

      {/* ---- Final Compilation ---- */}
      {book.book_output_status === "final_review" && (
        <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
          <h2 className="text-lg font-semibold mb-4">Final Compilation</h2>
          <NotesEditor
            label="Final review notes (optional)"
            initial={book.final_review_notes || ""}
            saving={busy}
            onSave={(v) =>
              act(updateBook, bookId, {
                final_review_notes: v,
                final_review_notes_status: "no_notes_needed",
              })
            }
          />
          <button
            disabled={busy}
            onClick={() => act(compileBook, bookId)}
            className="mt-4 px-5 py-2 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
          >
            {busy ? "Compiling..." : "Compile Final Book (.txt)"}
          </button>
        </section>
      )}

      {book.book_output_status === "compiled" && book.output_file_path && (
        <div className="bg-green-50 border border-green-200 rounded-xl p-4 text-sm text-green-800">
          Book compiled successfully. Output: <code>{book.output_file_path}</code>
        </div>
      )}
    </div>
  );
}
