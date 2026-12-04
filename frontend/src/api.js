import axios from "axios";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? "/api" : "http://localhost:8080"),
});

export function saveSession({ email, token }) {
  sessionStorage.setItem("vidhikai_token", token);
  sessionStorage.setItem("vidhikai_email", email);
  // Remove credentials and flags created by the previous browser-only account flow.
  for (const key of ["users", "user", "isLoggedIn", "resetCode"]) {
    localStorage.removeItem(key);
  }
}

export function currentUser() {
  const email = sessionStorage.getItem("vidhikai_email");
  return email && sessionStorage.getItem("vidhikai_token") ? { email } : null;
}

export function clearSession() {
  sessionStorage.removeItem("vidhikai_token");
  sessionStorage.removeItem("vidhikai_email");
}

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem("vidhikai_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export function errorMessage(error, fallback) {
  const detail = error.response?.data?.detail;
  return typeof detail === "string" ? detail : fallback;
}
