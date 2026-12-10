
import { useState, useRef } from "react";

import {
  sendMessage,
  getErrorMessage,
} from "../services/api";


export default function useChat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState("auto");
  const [error, setError] = useState(null);
  const [latestResponse, setLatestResponse] =
    useState(null);

  const busy = useRef(false);
  const generation = useRef(0);

  const askQuestion = async (question) => {
    const text = question.trim();

    if (!text || busy.current) return null;

    busy.current = true;

    const requestGeneration = generation.current;

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      timestamp: new Date().toISOString(),
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
    ]);

    setLoading(true);
    setError(null);

    try {
      const response = await sendMessage(text, mode);

      if (generation.current !== requestGeneration) {
        return null;
      }

      const assistantMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        timestamp: new Date().toISOString(),
        status: response.status,
        mode: response.mode,
        sources: response.sources || [],
        entities: response.entities || [],
        graphResults: response.graph_results || [],
        paths: response.paths || [],
        safety: response.safety,
        citationCheck: response.citation_check,
        latency: response.latency_ms,
        retrievalLatency: response.retrieval_latency_ms,
        llmLatency: response.llm_latency_ms,
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);

      setLatestResponse(response);

      return response;

    } catch (err) {
      if (generation.current === requestGeneration) {
        setError(getErrorMessage(err));
      }

      return null;

    } finally {
      busy.current = false;
      setLoading(false);
    }
  };


  const clearChat = () => {
    generation.current += 1;

    setMessages([]);
    setLatestResponse(null);
    setError(null);
  };


  return {
    messages,
    loading,
    mode,
    setMode,
    error,
    setError,
    latestResponse,
    askQuestion,
    clearChat,
  };
}
