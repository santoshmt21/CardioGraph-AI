
import { useState, useEffect, useRef } from "react";


export default function useSpeechSynthesis() {
  const [speaking, setSpeaking] = useState(false);
  const [paused, setPaused] = useState(false);
  const [voices, setVoices] = useState([]);

  const utteranceRef = useRef(null);

  const supported =
    typeof window !== "undefined" &&
    "speechSynthesis" in window;


  useEffect(() => {
    if (!supported) return;

    const loadVoices = () => {
      setVoices(window.speechSynthesis.getVoices());
    };

    loadVoices();

    window.speechSynthesis.addEventListener(
      "voiceschanged",
      loadVoices
    );

    return () => {
      window.speechSynthesis.removeEventListener(
        "voiceschanged",
        loadVoices
      );

      window.speechSynthesis.cancel();
    };
  }, [supported]);


  const cleanText = (text) => {
    return text
      .replace(/\[S\d+\]/g, "")
      .replace(/[*#_`]/g, "")
      .replace(/https?:\/\/\S+/g, "")
      .replace(/\s+/g, " ")
      .trim();
  };


  const speak = (text, options = {}) => {
    if (!supported || !text) return;

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(
      cleanText(text)
    );

    utterance.lang = options.lang || "en-IN";
    utterance.rate = options.rate || 0.95;
    utterance.pitch = options.pitch || 1;
    utterance.volume = 1;

    const preferredVoice =
      voices.find(
        (voice) =>
          voice.lang === utterance.lang &&
          voice.localService
      ) ||
      voices.find(
        (voice) =>
          voice.lang.startsWith("en") &&
          voice.localService
      );

    if (preferredVoice) {
      utterance.voice = preferredVoice;
    }

    utterance.onstart = () => {
      setSpeaking(true);
      setPaused(false);
    };

    utterance.onend = () => {
      setSpeaking(false);
      setPaused(false);
    };

    utterance.onerror = () => {
      setSpeaking(false);
      setPaused(false);
    };

    utteranceRef.current = utterance;

    window.speechSynthesis.speak(utterance);
  };


  const stop = () => {
    if (!supported) return;

    window.speechSynthesis.cancel();

    setSpeaking(false);
    setPaused(false);
  };


  const pause = () => {
    if (!supported || !speaking) return;

    window.speechSynthesis.pause();
    setPaused(true);
  };


  const resume = () => {
    if (!supported || !paused) return;

    window.speechSynthesis.resume();
    setPaused(false);
  };


  return {
    supported,
    speaking,
    paused,
    voices,
    speak,
    stop,
    pause,
    resume,
  };
}
