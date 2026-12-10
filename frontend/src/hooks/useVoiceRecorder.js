
import { useState, useRef, useEffect } from "react";

import {
  transcribeAudio,
  getErrorMessage,
} from "../services/api";


export default function useVoiceRecorder() {
  const [recording, setRecording] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [error, setError] = useState(null);
  const [duration, setDuration] = useState(0);

  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);
  const mountedRef = useRef(true);
  const startingRef = useRef(false);

  const releaseMicrophone = () => {
    streamRef.current?.getTracks().forEach(
      (track) => track.stop()
    );

    streamRef.current = null;
  };

  const stopRecording = () => {
    const recorder = recorderRef.current;

    if (recorder?.state === "recording") {
      recorder.stop();
    }
  };

  const startRecording = async () => {
    if (
      startingRef.current ||
      recording ||
      transcribing
    ) return;

    startingRef.current = true;

    try {
      setError(null);
      setTranscript("");
      setDuration(0);

      if (
        !navigator.mediaDevices?.getUserMedia ||
        !window.MediaRecorder
      ) {
        throw new Error(
          "Microphone recording is not supported."
        );
      }

      const stream =
        await navigator.mediaDevices.getUserMedia({
          audio: true,
        });

      if (!mountedRef.current) {
        stream.getTracks().forEach(
          (track) => track.stop()
        );
        return;
      }

      streamRef.current = stream;
      chunksRef.current = [];

      const formats = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4",
        "audio/ogg",
      ];

      const mimeType = formats.find(
        (format) =>
          MediaRecorder.isTypeSupported(format)
      );

      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream);

      recorderRef.current = recorder;

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        clearInterval(timerRef.current);
        releaseMicrophone();

        if (!mountedRef.current) return;

        setRecording(false);
        setTranscribing(true);

        try {
          const type =
            recorder.mimeType || "audio/webm";

          const audioBlob = new Blob(
            chunksRef.current,
            { type }
          );

          const extension = type.includes("mp4")
            ? "mp4"
            : type.includes("ogg")
              ? "ogg"
              : "webm";

          const result = await transcribeAudio(
            audioBlob,
            `recording.${extension}`
          );

          if (mountedRef.current) {
            setTranscript(result.text || "");
          }

        } catch (err) {
          if (mountedRef.current) {
            setError(getErrorMessage(err));
          }

        } finally {
          chunksRef.current = [];

          if (mountedRef.current) {
            setTranscribing(false);
          }
        }
      };

      recorder.start();
      setRecording(true);

      const startedAt = Date.now();

      timerRef.current = setInterval(() => {
        const seconds = Math.floor(
          (Date.now() - startedAt) / 1000
        );

        setDuration(seconds);

        // Limit recordings to 60 seconds.
        if (seconds >= 60) {
          stopRecording();
        }
      }, 1000);

    } catch (err) {
      releaseMicrophone();

      setError(
        err.name === "NotAllowedError"
          ? "Microphone permission was denied."
          : err.message || "Unable to access microphone."
      );

    } finally {
      startingRef.current = false;
    }
  };


  useEffect(() => {
    mountedRef.current = true;

    return () => {
      mountedRef.current = false;

      clearInterval(timerRef.current);

      const recorder = recorderRef.current;

      if (recorder) {
        recorder.onstop = null;

        if (recorder.state === "recording") {
          recorder.stop();
        }
      }

      releaseMicrophone();
    };
  }, []);


  return {
    recording,
    transcribing,
    transcript,
    setTranscript,
    error,
    duration,
    startRecording,
    stopRecording,
  };
}
