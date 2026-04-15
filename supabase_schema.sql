-- ============================================================
-- Automated Book Generation System - Supabase Schema
-- ============================================================

-- Enums for status tracking
CREATE TYPE outline_notes_status AS ENUM ('yes', 'no', 'no_notes_needed');
CREATE TYPE chapter_notes_status AS ENUM ('yes', 'no', 'no_notes_needed');
CREATE TYPE book_output_status AS ENUM ('draft', 'outline_pending', 'outline_review', 'chapters_in_progress', 'final_review', 'paused', 'compiled');
CREATE TYPE chapter_status AS ENUM ('pending', 'generating', 'review', 'approved', 'regenerating');

-- ============================================================
-- Books table
-- ============================================================
CREATE TABLE books (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    notes_on_outline_before TEXT,
    outline TEXT,
    notes_on_outline_after TEXT,
    status_outline_notes outline_notes_status DEFAULT 'no',
    final_review_notes TEXT,
    final_review_notes_status outline_notes_status DEFAULT 'no',
    book_output_status book_output_status DEFAULT 'draft',
    output_file_path TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================
-- Chapters table
-- ============================================================
CREATE TABLE chapters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id UUID NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    chapter_number INTEGER NOT NULL,
    title TEXT,
    content TEXT,
    summary TEXT,
    chapter_notes TEXT,
    chapter_notes_status chapter_notes_status DEFAULT 'no',
    status chapter_status DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (book_id, chapter_number)
);

-- ============================================================
-- Notifications log
-- ============================================================
CREATE TABLE notifications_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    book_id UUID REFERENCES books(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    message TEXT,
    sent_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================
-- Indexes
-- ============================================================
CREATE INDEX idx_chapters_book_id ON chapters(book_id);
CREATE INDEX idx_chapters_book_number ON chapters(book_id, chapter_number);
CREATE INDEX idx_notifications_book_id ON notifications_log(book_id);
CREATE INDEX idx_books_status ON books(book_output_status);

-- ============================================================
-- Auto-update updated_at trigger
-- ============================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER books_updated_at
    BEFORE UPDATE ON books
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER chapters_updated_at
    BEFORE UPDATE ON chapters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- Row Level Security (RLS)
-- Enable RLS but allow all operations via service key
-- ============================================================
ALTER TABLE books ENABLE ROW LEVEL SECURITY;
ALTER TABLE chapters ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications_log ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow all for service role" ON books
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all for service role" ON chapters
    FOR ALL USING (true) WITH CHECK (true);

CREATE POLICY "Allow all for service role" ON notifications_log
    FOR ALL USING (true) WITH CHECK (true);
