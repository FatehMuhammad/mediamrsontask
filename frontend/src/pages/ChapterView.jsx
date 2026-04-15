import { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import {
  getChapter,
  getBook,
  updateChapter,
  generateChapter,
  regenerateChapter,
  approveChapter,
} from "../api";
import StatusBadge from "../components/StatusBadge";
import NotesEditor from "../components/NotesEditor";

export default function ChapterView() {
  const { chapterId } = useParams();
  const [chapter, setChapter] = useState(null);
  const [book, setBook] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  const refresh = useCallback(async () => {
    try {
      const { data: ch } = await getChapter(chapterId);
      setChapter(ch);
      const { data: bk } = await getBook(ch.book_id);
      setBook(bk);
    } catch {
      setMsg("Failed to load chapter.");
    } finally {
      setLoading(false);
    }
  }, [chapterId]);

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
  if (!chapter) return <p className="text-red-500">Chapter not found.</p>;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        {book && (
          <Link
            to={`/books/${book.id}`}
            className="text-sm text-indigo-600 hover:underline"
          >
            &larr; {book.title}
          </Link>
        )}
        <h1 className="text-2xl font-bold mt-2">
          Chapter {chapter.chapter_number}: {chapter.title || "Untitled"}
        </h1>
        <StatusBadge status={chapter.status} />
      </div>

      {msg && (
        <div className="bg-blue-50 border border-blue-200 text-blue-800 text-sm rounded-lg p-3">
          {msg}
        </div>
      )}

      {/* Generate button for pending chapters */}
      {chapter.status === "pending" && (
        <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm space-y-4">
          <h2 className="text-lg font-semibold">Generate This Chapter</h2>
          <NotesEditor
            label="Chapter notes (optional — provide guidance before generating)"
            initial={chapter.chapter_notes || ""}
            saving={busy}
            onSave={(v) =>
              act(updateChapter, chapterId, {
                chapter_notes: v,
                chapter_notes_status: "no_notes_needed",
              })
            }
          />
          <button
            disabled={busy}
            onClick={() => act(generateChapter, chapterId)}
            className="px-5 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
          >
            {busy ? "Generating..." : "Generate Chapter"}
          </button>
        </section>
      )}

      {/* Chapter content */}
      {chapter.content && (
        <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
          <h2 className="text-lg font-semibold mb-4">Content</h2>
          <div className="prose prose-sm max-w-none">
            <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-gray-800">
              {chapter.content}
            </pre>
          </div>
        </section>
      )}

      {/* Summary */}
      {chapter.summary && (
        <section className="bg-gray-50 border border-gray-200 rounded-xl p-6">
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-2">
            Chapter Summary (used as context for next chapters)
          </h2>
          <p className="text-sm text-gray-700">{chapter.summary}</p>
        </section>
      )}

      {/* Review actions */}
      {chapter.status === "review" && (
        <section className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm space-y-4">
          <h2 className="text-lg font-semibold">Review</h2>
          <NotesEditor
            label="Revision notes (will be used if you regenerate)"
            initial={chapter.chapter_notes || ""}
            saving={busy}
            onSave={(v) =>
              act(updateChapter, chapterId, { chapter_notes: v })
            }
          />
          <div className="flex gap-3">
            <button
              disabled={busy || !chapter.chapter_notes}
              onClick={() => act(regenerateChapter, chapterId)}
              className="px-4 py-2 border border-indigo-600 text-indigo-600 text-sm font-medium rounded-lg hover:bg-indigo-50 disabled:opacity-50 transition-colors"
            >
              Regenerate
            </button>
            <button
              disabled={busy}
              onClick={() => act(approveChapter, chapterId)}
              className="px-4 py-2 bg-green-600 text-white text-sm font-medium rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
            >
              Approve Chapter
            </button>
          </div>
        </section>
      )}

      {chapter.status === "approved" && (
        <div className="bg-green-50 border border-green-200 rounded-xl p-4 text-sm text-green-800">
          This chapter has been approved.
        </div>
      )}
    </div>
  );
}
