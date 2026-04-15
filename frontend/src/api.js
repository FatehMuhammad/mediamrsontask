import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// ---- Books ----
export const listBooks = () => api.get("/books/");
export const getBook = (id) => api.get(`/books/${id}`);
export const createBook = (data) => api.post("/books/", data);
export const updateBook = (id, data) => api.patch(`/books/${id}`, data);
export const generateOutline = (id) => api.post(`/books/${id}/generate-outline`);
export const regenerateOutline = (id) => api.post(`/books/${id}/regenerate-outline`);
export const approveOutline = (id) => api.post(`/books/${id}/approve-outline`);
export const compileBook = (id) => api.post(`/books/${id}/compile`);

// ---- Chapters ----
export const listChapters = (bookId) => api.get(`/chapters/book/${bookId}`);
export const getChapter = (id) => api.get(`/chapters/${id}`);
export const updateChapter = (id, data) => api.patch(`/chapters/${id}`, data);
export const generateChapter = (id) => api.post(`/chapters/${id}/generate`);
export const regenerateChapter = (id) => api.post(`/chapters/${id}/regenerate`);
export const approveChapter = (id) => api.post(`/chapters/${id}/approve`);
export const generateNextChapter = (bookId) =>
  api.post(`/chapters/book/${bookId}/generate-next`);

// ---- Import ----
export const importExcel = (file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/import/excel", form);
};
