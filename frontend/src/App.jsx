import { Routes, Route, Link } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import BookDetail from "./pages/BookDetail";
import ChapterView from "./pages/ChapterView";

export default function App() {
  return (
    <div className="min-h-screen">
      <nav className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <Link to="/" className="text-xl font-bold text-indigo-600">
          Book Generator
        </Link>
        <span className="text-sm text-gray-400">Editor Dashboard</span>
      </nav>

      <main className="max-w-6xl mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/books/:bookId" element={<BookDetail />} />
          <Route path="/chapters/:chapterId" element={<ChapterView />} />
        </Routes>
      </main>
    </div>
  );
}
