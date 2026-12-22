import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 120000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const sendMessage = async (message, timezone) => {
  const response = await api.post("/api/v1/chat", {
    message,
    timezone,
  });

  return response.data;
};

export const checkHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};