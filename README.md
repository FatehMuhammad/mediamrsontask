# Automated Book Generation System

A modular, full-stack system that accepts a book title, generates an outline via LLM, writes chapters with feedback-based gating logic, and compiles the final draft — all with human-in-the-loop editing at every stage.

## Tech Stack

| Component           | Tool                                     |
| ------------------- | ---------------------------------------- |
| Backend / API       | Python 3.10+, FastAPI, Uvicorn           |
| AI Model            | OpenAI GPT-4o (generation), GPT-4o-mini (summaries) |
| Database            | Supabase (PostgreSQL)                    |
| Input Source        | Local Excel (.xlsx)                      |
| Frontend Dashboard  | React 18, Vite, Tailwind CSS             |
| Notifications       | Email via SMTP                           |
| Output              | `.txt` file                              |

## Architecture

```
Excel (.xlsx)  ──►  FastAPI Backend  ──►  OpenAI GPT-4o
                        │
     Editor Web UI  ◄──┤──►  Supabase DB
                        │
                        ├──►  SMTP Email Notifications
                        └──►  .txt Output File
```

## Workflow

1. **Import** — Upload an Excel file (or create a book via the UI) with title + outline notes.
2. **Outline Generation** — The system calls GPT-4o to produce a structured outline based on the title and editor notes. The editor can review, add revision notes, and regenerate.
3. **Chapter Generation** — Each chapter is generated individually. Previous chapter summaries are injected as context so the book maintains coherence. The editor can review and regenerate each chapter.
4. **Final Compilation** — Once all chapters are approved, the system compiles the book into a `.txt` file.
5. **Notifications** — Email alerts are sent at key milestones (outline ready, chapter ready, book compiled, errors).

## Project Structure

```
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── config.py                # Environment settings
│   ├── requirements.txt
│   ├── models/schemas.py        # Pydantic request/response models
│   ├── services/
│   │   ├── llm_service.py       # OpenAI integration
│   │   ├── supabase_service.py  # Database operations
│   │   ├── excel_service.py     # Excel parsing
│   │   ├── notification_service.py  # SMTP emails
│   │   └── compiler_service.py  # .txt compilation
│   ├── routes/
│   │   ├── books.py             # Book lifecycle endpoints
│   │   ├── chapters.py          # Chapter endpoints
│   │   └── import_routes.py     # Excel import
│   └── prompts/templates.py     # LLM prompt templates
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Router setup
│   │   ├── api.js               # Axios API client
│   │   ├── pages/               # Dashboard, BookDetail, ChapterView
│   │   └── components/          # StatusBadge, NotesEditor, OutlineView
│   └── ...config files
├── input/books_input.xlsx       # Sample input file
├── output/                      # Generated .txt files
├── supabase_schema.sql          # Database migration
├── .env.example                 # Environment variable template
└── README.md
```

## Setup Instructions

### 1. Supabase

1. Create a new project at [supabase.com](https://supabase.com).
2. Open the SQL Editor and run the contents of `supabase_schema.sql`.
3. Copy your project URL and **service role** key from Settings → API.

### 2. Environment Variables

```bash
cp .env.example .env
```

Fill in `.env`:

```
OPENAI_API_KEY=sk-...
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-service-role-key
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
NOTIFICATION_EMAIL=editor@example.com
```

### 3. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API docs will be available at `http://localhost:8000/docs`.

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard will be at `http://localhost:5173`. The Vite dev server proxies `/api` requests to the backend.

## API Endpoints

### Books

| Method | Endpoint                              | Description                         |
| ------ | ------------------------------------- | ----------------------------------- |
| GET    | `/api/books/`                         | List all books                      |
| GET    | `/api/books/{id}`                     | Get a single book                   |
| POST   | `/api/books/`                         | Create a new book                   |
| PATCH  | `/api/books/{id}`                     | Update book fields (notes, status)  |
| POST   | `/api/books/{id}/generate-outline`    | Generate outline (with gating)      |
| POST   | `/api/books/{id}/regenerate-outline`  | Regenerate with revision notes      |
| POST   | `/api/books/{id}/approve-outline`     | Approve outline, move to chapters   |
| POST   | `/api/books/{id}/compile`             | Compile final .txt (with gating)    |

### Chapters

| Method | Endpoint                                    | Description                          |
| ------ | ------------------------------------------- | ------------------------------------ |
| GET    | `/api/chapters/book/{bookId}`               | List chapters for a book             |
| GET    | `/api/chapters/{id}`                        | Get a single chapter                 |
| PATCH  | `/api/chapters/{id}`                        | Update notes/status                  |
| POST   | `/api/chapters/{id}/generate`               | Generate chapter (with gating)       |
| POST   | `/api/chapters/{id}/regenerate`             | Regenerate with editor notes         |
| POST   | `/api/chapters/{id}/approve`                | Approve chapter                      |
| POST   | `/api/chapters/book/{bookId}/generate-next` | Auto-generate next pending chapter   |

### Import

| Method | Endpoint           | Description                |
| ------ | ------------------ | -------------------------- |
| POST   | `/api/import/excel`| Upload .xlsx to create books |

## Gating Logic

Every generation step enforces conditional branching:

- **`yes`** → System waits for the editor to provide notes.
- **`no_notes_needed`** → Proceeds with generation immediately.
- **`no` / empty** → System pauses and sends a notification.

This applies to outline generation, each chapter, and final compilation.

## Context Chaining

Before generating Chapter N, the system queries summaries of all chapters 1 through N-1 from Supabase and injects them into the GPT prompt. This ensures each chapter builds on what came before, maintaining narrative coherence across the entire book.

## Excel Input Format

The sample `input/books_input.xlsx` has three columns:

| title (required) | notes_on_outline_before (required) | status_outline_notes |
| --- | --- | --- |
| The Future of Renewable Energy | Focus on solar, wind... | no_notes_needed |
