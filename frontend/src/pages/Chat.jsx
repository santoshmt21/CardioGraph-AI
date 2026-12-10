import { useEffect, useMemo, useState } from "react";

import ChatInput from "../components/ChatInput";
import ChatMessage from "../components/ChatMessage";
import KnowledgeGraph from "../components/KnowledgeGraph";
import LoadingIndicator from "../components/LoadingIndicator";
import RetrievalSelector from "../components/RetrievalSelector";
import useChat from "../hooks/useChat";
import useSpeechSynthesis from "../hooks/useSpeechSynthesis";
import useVoiceRecorder from "../hooks/useVoiceRecorder";

const SAMPLE_QUESTIONS = [
  "What is type 2 diabetes?",
  "What are the complications of hypertension?",
  "What is the relationship between type 2 diabetes and eGFR?",
];

export default function Chat() {
  const chat = useChat();
  const voice = useVoiceRecorder();
  const speech = useSpeechSynthesis();
  const { transcript, setTranscript } = voice;
  const [text, setText] = useState("");

  useEffect(() => {
    if (!transcript) return;
    setText(transcript);
    setTranscript("");
  }, [setTranscript, transcript]);

  const graph = useMemo(() => {
    const response = chat.latestResponse;
    const nodes = new Map();
    const links = new Map();
    const edges = [
      ...(response?.graph_results || []),
      ...(response?.paths || []).flatMap((path) =>
        (path.steps || []).flat(),
      ),
    ];

    for (const entity of response?.entities || []) {
      nodes.set(entity.id, {
        id: entity.id,
        name: entity.name,
        type: entity.type,
      });
    }

    for (const edge of edges) {
      if (!edge.source_id || !edge.target_id || edge.review_status !== "source_curated") {
        continue;
      }

      for (const [id, name] of [
        [edge.source_id, edge.source_entity],
        [edge.target_id, edge.target_entity],
      ]) {
        if (!nodes.has(id)) nodes.set(id, { id, name, type: "Unknown" });
      }

      const key = [
        edge.source_id,
        edge.target_id,
        edge.relationship,
        edge.source_url,
        edge.evidence,
      ].join("|");
      links.set(key, { ...edge, source: edge.source_id, target: edge.target_id });
    }

    return { nodes: [...nodes.values()], links: [...links.values()] };
  }, [chat.latestResponse]);

  async function sendQuestion(question) {
    speech.stop();
    setText("");
    await chat.askQuestion(question);
  }

  function clearConversation() {
    speech.stop();
    chat.clearChat();
    setText("");
  }

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-medium tracking-tight sm:text-4xl">AI assistant</h1>
          <p className="mt-1 text-sm text-gray-500">
            Ask educational cardiometabolic questions via voice or text.
          </p>
        </div>
        <RetrievalSelector mode={chat.mode} onChange={chat.setMode} disabled={chat.loading} />
      </header>

      <div className="rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
        Educational use only. Do not enter personal health information. Questions and audio are
        sent to Groq.
      </div>

      <div className="grid items-stretch gap-5 lg:grid-cols-12">
        <section className="glass-panel flex min-w-0 flex-col gap-4 p-5 lg:col-span-7">
          <div className="flex items-center justify-between border-b border-gray-200 pb-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-500">
              Conversation
            </span>
            <button
              type="button"
              className="text-xs font-medium text-gray-500 hover:text-[#111318]"
              disabled={chat.loading || voice.recording || voice.transcribing}
              onClick={clearConversation}
            >
              Clear conversation
            </button>
          </div>

          <div className="max-h-[55vh] min-h-64 space-y-3 overflow-y-auto pr-1">
            {!chat.messages.length && (
              <div className="space-y-3">
                <h2 className="text-lg font-medium">Explore medical knowledge</h2>
                {SAMPLE_QUESTIONS.map((question) => (
                  <button
                    key={question}
                    type="button"
                    className="block rounded-xl border border-gray-200 bg-white p-3 text-left text-sm transition hover:border-violet-300 hover:bg-violet-50"
                    onClick={() => setText(question)}
                  >
                    {question}
                  </button>
                ))}
              </div>
            )}
            {chat.messages.map((message) => (
              <ChatMessage key={message.id} message={message} speech={speech} />
            ))}
            {chat.loading && <LoadingIndicator text="Retrieving evidence and generating answer…" />}
          </div>

          {(chat.error || voice.error) && (
            <p role="alert" className="text-sm text-red-600">
              {chat.error || voice.error}
            </p>
          )}

          <ChatInput
            value={text}
            onChange={setText}
            onSend={sendQuestion}
            loading={chat.loading}
            voice={voice}
            speech={speech}
          />
          <p className="text-xs text-gray-500">
            Record, review the transcript, then send. Each question is processed independently.
          </p>
        </section>

        <section className="glass-panel min-w-0 p-5 lg:col-span-5">
          <h2 className="mb-1 font-semibold">Retrieved knowledge graph</h2>
          <p className="mb-4 text-xs text-gray-500">
            {chat.latestResponse
              ? "Source-curated relationships retrieved for this response."
              : "Ask a question to visualize retrieved entity paths."}
          </p>
          <KnowledgeGraph data={graph} height={390} />
          {chat.latestResponse?.paths?.map((path, index) => (
            <p key={index} className="mt-3 text-sm text-indigo-600">
              {path.names?.join(" → ")}
            </p>
          ))}
        </section>
      </div>
    </div>
  );
}
