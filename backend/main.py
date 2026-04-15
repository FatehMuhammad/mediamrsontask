from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.books import router as books_router
from routes.chapters import router as chapters_router
from routes.import_routes import router as import_router

app = FastAPI(
    title="Automated Book Generation System",
    description="A modular system that generates books using LLMs with human-in-the-loop editing.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books_router, prefix="/api/books", tags=["Books"])
app.include_router(chapters_router, prefix="/api/chapters", tags=["Chapters"])
app.include_router(import_router, prefix="/api/import", tags=["Import"])


@app.get("/")
async def root():
    return {"message": "Automated Book Generation System API", "docs": "/docs"}
