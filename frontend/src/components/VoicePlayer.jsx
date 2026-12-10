import { Square, Volume2 } from "lucide-react";

export default function VoicePlayer({ speech, text }) {
  return (
    <button
      className="flex items-center gap-2 text-sm text-indigo-600"
      disabled={!speech.supported}
      onClick={() => (speech.speaking ? speech.stop() : speech.speak(text))}
    >
      {speech.speaking ? <Square size={16} /> : <Volume2 size={16} />}
      {speech.speaking ? "Stop audio" : "Read aloud"}
    </button>
  );
}
