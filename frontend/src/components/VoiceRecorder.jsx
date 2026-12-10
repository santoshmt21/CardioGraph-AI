import { Mic, Square } from "lucide-react";

export default function VoiceRecorder({ voice, disabled, onStart }) {
  const label = voice.recording ? "Stop recording" : "Record voice";

  return (
    <button
      type="button"
      aria-label={label}
      disabled={!voice.recording && (disabled || voice.transcribing)}
      className="flex items-center gap-2 rounded-xl border border-gray-300 bg-white p-3 text-[#111318]"
      onClick={() => {
        if (voice.recording) {
          voice.stopRecording();
        } else {
          onStart?.();
          voice.startRecording();
        }
      }}
    >
      {voice.recording ? (
        <>
          <Square className="text-red-500" size={18} />
          {voice.duration}s
        </>
      ) : voice.transcribing ? (
        "Transcribing…"
      ) : (
        <Mic size={20} />
      )}
    </button>
  );
}
