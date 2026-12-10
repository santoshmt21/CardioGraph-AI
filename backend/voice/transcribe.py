
import os

from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


class VoiceTranscriber:

    def __init__(self):

        self.client = Groq(
            api_key=os.environ["GROQ_API_KEY"]
        )

        self.model = os.getenv(
            "ASR_MODEL",
            "whisper-large-v3-turbo"
        )

    def transcribe(
        self,
        filename,
        audio_bytes
    ):

        if not audio_bytes:
            raise ValueError("Audio file is empty")

        transcription = (
            self.client.audio.transcriptions.create(
                file=(filename, audio_bytes),
                model=self.model,
                response_format="json",
                temperature=0.0
            )
        )

        return {
            "text": transcription.text.strip(),
            "model": self.model
        }
