"""Backend configuration."""

import os

from dotenv import load_dotenv

load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv(
    "LLM_MODEL", "openai/gpt-oss-20b"
)
ASR_MODEL = os.getenv(
    "ASR_MODEL", "whisper-large-v3-turbo"
)
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000"
    ).split(",")
    if origin.strip()
]

MAX_AUDIO_SIZE = 10 * 1024 * 1024
CHAT_RATE_LIMIT = 10
VOICE_RATE_LIMIT = 5
RATE_LIMIT_WINDOW = 60
MAX_CONCURRENT_REQUESTS = 2
