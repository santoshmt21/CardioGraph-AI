import { Send } from "lucide-react";

import VoiceRecorder from "./VoiceRecorder";

export default function ChatInput({
  value,
  onChange,
  onSend,
  loading,
  voice,
  speech,
}) {
  const handleSubmit = (event) => {
    event.preventDefault();
    if (value.trim()) onSend(value);
  };

  return (
    <form className="flex flex-wrap items-end gap-2" onSubmit={handleSubmit}>
      <textarea
        aria-label="Medical question"
        maxLength={1000}
        rows={2}
        className="min-w-40 flex-1 rounded-xl border border-gray-300 bg-white p-3 text-[#111318] placeholder:text-gray-400"
        placeholder="Ask an educational medical question…"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
      <VoiceRecorder voice={voice} disabled={loading} onStart={speech.stop} />
      <button
        className="rounded-xl bg-[#111318] p-3 text-white transition hover:bg-[#635BFF]"
        disabled={loading || voice.recording || voice.transcribing || !value.trim()}
        aria-label="Send"
      >
        <Send size={20} />
      </button>
    </form>
  );
}
