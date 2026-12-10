import ReactMarkdown from "react-markdown";

import SourceCard from "./SourceCard";
import VoicePlayer from "./VoicePlayer";

export default function ChatMessage({ message, speech }) {
  const isUser = message.role === "user";

  return (
    <article
      className={`rounded-2xl border p-4 ${
        isUser
          ? "ml-8 border-[#111318] bg-[#111318] text-white"
          : "mr-4 border-gray-200 bg-white text-[#111318] shadow-sm"
      }`}
    >
      <div className={`mb-3 text-xs ${isUser ? "text-gray-300" : "text-gray-500"}`}>
        {isUser ? "You" : `CardioGraph AI · ${message.mode || "none"}`}
        {message.latency != null ? ` · ${message.latency} ms` : ""}
      </div>

      {message.status === "safety_response" && (
        <p className="mb-2 text-amber-700">Safety response</p>
      )}
      {message.status === "citation_validation_failed" && (
        <p className="mb-2 text-amber-700">Answer withheld: citation validation failed</p>
      )}

      <div className="break-words whitespace-pre-wrap">
        <ReactMarkdown>{message.content || ""}</ReactMarkdown>
      </div>

      {!isUser && (
        <div className="mt-4 space-y-3">
          <VoicePlayer speech={speech} text={message.content} />
          {message.sources?.length > 0 && (
            <>
              <p className="text-xs text-gray-500">
                {message.status === "success"
                  ? "Cited sources"
                  : "Retrieved sources (not validated citations)"}
              </p>
              {message.sources.map((source) => (
                <SourceCard key={source.id} source={source} />
              ))}
            </>
          )}
        </div>
      )}
    </article>
  );
}
