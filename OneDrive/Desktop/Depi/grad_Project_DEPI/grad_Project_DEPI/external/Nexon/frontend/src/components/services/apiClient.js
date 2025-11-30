import axios from "axios";

// Base URL for the backend API.
// - In dev you can set VITE_API_URL in a .env file, e.g. "http://localhost:8000"
// - Fallback to localhost:8000 if env var is not set.
const baseURL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const apiClient = axios.create({
  baseURL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const API_BASE_URL = baseURL;

export default apiClient;


