import asyncio
import time
from collections import deque

from starlette.responses import JSONResponse

from config import (
    CHAT_RATE_LIMIT,
    VOICE_RATE_LIMIT,
    RATE_LIMIT_WINDOW,
    MAX_CONCURRENT_REQUESTS,
    MAX_AUDIO_SIZE
)


class APIProtectionMiddleware:
    def __init__(self, app):
        self.app = app
        self.requests = {
            "/api/chat": deque(),
            "/api/transcribe": deque()
        }
        self.active_requests = 0
        self.lock = asyncio.Lock()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope["path"]
        if (
            scope["method"] != "POST"
            or path not in self.requests
        ):
            await self.app(scope, receive, send)
            return

        async def reject(status, message):
            response = JSONResponse(
                status_code=status,
                content={"detail": message}
            )
            await response(scope, receive, send)

        max_body = (
            MAX_AUDIO_SIZE + 65536
            if path == "/api/transcribe"
            else 16384
        )
        content_length = next(
            (
                value
                for name, value in scope.get("headers", [])
                if name.lower() == b"content-length"
            ),
            None
        )
        if content_length is not None:
            try:
                body_length = int(content_length)
            except ValueError:
                await reject(400, "Invalid Content-Length header.")
                return

            if body_length < 0:
                await reject(400, "Invalid Content-Length header.")
                return

            if body_length > max_body:
                await reject(
                    413,
                    "Request body exceeds the allowed size."
                )
                return

        rate_limit = (
            CHAT_RATE_LIMIT
            if path == "/api/chat"
            else VOICE_RATE_LIMIT
        )

        async with self.lock:
            now = time.monotonic()
            request_times = self.requests[path]
            while (
                request_times
                and now - request_times[0] >= RATE_LIMIT_WINDOW
            ):
                request_times.popleft()

            if len(request_times) >= rate_limit:
                rejection = (
                    429,
                    "Rate limit exceeded. Please try again later."
                )
            elif self.active_requests >= MAX_CONCURRENT_REQUESTS:
                rejection = (
                    503,
                    "Server is busy. Please try again shortly."
                )
            else:
                request_times.append(now)
                self.active_requests += 1
                rejection = None

        if rejection is not None:
            await reject(*rejection)
            return

        try:
            messages = []
            total_body_size = 0
            while True:
                message = await receive()
                messages.append(message)

                if message["type"] == "http.disconnect":
                    break

                total_body_size += len(
                    message.get("body", b"")
                )
                if total_body_size > max_body:
                    await reject(
                        413,
                        "Request body exceeds the allowed size."
                    )
                    return

                if not message.get("more_body", False):
                    break

            message_index = 0

            async def replay_receive():
                nonlocal message_index
                if message_index < len(messages):
                    message = messages[message_index]
                    message_index += 1
                    return message
                return {"type": "http.disconnect"}

            await self.app(scope, replay_receive, send)
        finally:
            async with self.lock:
                self.active_requests -= 1
