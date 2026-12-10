
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  import.meta.env.VITE_API_BASE_URL ||
  "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});


// Backend health
export const getHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};


// Knowledge base statistics
export const getStats = async () => {
  const response = await api.get("/api/stats");
  return response.data;
};


// Send medical question
export const sendMessage = async (
  question,
  mode = "auto"
) => {
  const response = await api.post("/api/chat", {
    question,
    mode,
  });

  return response.data;
};


// Retrieve knowledge graph
export const getGraph = async ({
  curatedOnly = true,
  entity = null,
  depth = 2,
} = {}) => {
  const response = await api.get("/api/graph", {
    params: {
      curated_only: curatedOnly,
      entity,
      depth,
    },
  });

  return response.data;
};


// Search medical entities
export const searchEntities = async (
  query = "",
  nodeType = null,
  limit = 20
) => {
  const response = await api.get("/api/entities", {
    params: {
      q: query,
      node_type: nodeType,
      limit,
    },
  });

  return response.data;
};


// Audio transcription
export const transcribeAudio = async (
  audioBlob,
  filename = "recording.webm"
) => {
  const formData = new FormData();

  formData.append("file", audioBlob, filename);

  const response = await api.post(
    "/api/transcribe",
    formData
  );

  return response.data;
};


// Evaluation results
export const getEvaluation = async () => {
  const response = await api.get("/api/evaluation");
  return response.data;
};


// Centralized error handling
export const getErrorMessage = (error) => {
  if (error.response?.status === 429) {
    return "AI service rate limit reached. Please try again later.";
  }

  if (error.response?.status === 503) {
    return "AI service is temporarily unavailable.";
  }

  if (error.code === "ECONNABORTED") {
    return "Request timed out. Please try again.";
  }

  if (!error.response) {
    return "Unable to connect to the backend server.";
  }

  const detail = error.response?.data?.detail;

  return typeof detail === "string"
    ? detail
    : "Something went wrong. Please try again.";
};

export default api;
