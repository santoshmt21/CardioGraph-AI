import asyncio
import unittest

from middleware import APIProtectionMiddleware


async def respond_ok(scope, receive, send):
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": []
    })
    await send({
        "type": "http.response.body",
        "body": b"ok"
    })


def make_scope(path="/api/chat", body=b"{}"):
    return {
        "type": "http",
        "method": "POST",
        "path": path,
        "headers": [],
        "body": body
    }


async def invoke(middleware, scope):
    messages = [{
        "type": "http.request",
        "body": scope.pop("body", b""),
        "more_body": False
    }]
    sent = []

    async def receive():
        if messages:
            return messages.pop(0)
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    await middleware(scope, receive, send)
    return next(
        message["status"]
        for message in sent
        if message["type"] == "http.response.start"
    )


class APIProtectionMiddlewareTests(unittest.IsolatedAsyncioTestCase):
    async def test_rejects_chat_body_over_16_kb(self):
        middleware = APIProtectionMiddleware(respond_ok)

        status = await invoke(
            middleware,
            make_scope(body=b"x" * (16 * 1024 + 1))
        )

        self.assertEqual(status, 413)

    async def test_limits_chat_requests_per_window(self):
        middleware = APIProtectionMiddleware(respond_ok)

        statuses = [
            await invoke(middleware, make_scope())
            for _ in range(11)
        ]

        self.assertEqual(statuses[:10], [200] * 10)
        self.assertEqual(statuses[10], 429)

    async def test_rejects_excess_concurrent_requests(self):
        both_started = asyncio.Event()
        release = asyncio.Event()
        started_count = 0

        async def blocking_app(scope, receive, send):
            nonlocal started_count
            started_count += 1
            if started_count == 2:
                both_started.set()
            await release.wait()
            await respond_ok(scope, receive, send)

        middleware = APIProtectionMiddleware(blocking_app)
        requests = [
            asyncio.create_task(
                invoke(middleware, make_scope(path=path))
            )
            for path in ("/api/chat", "/api/transcribe")
        ]
        await both_started.wait()

        rejected_status = await invoke(
            middleware,
            make_scope(path="/api/chat")
        )
        release.set()
        accepted_statuses = await asyncio.gather(*requests)

        self.assertEqual(accepted_statuses, [200, 200])
        self.assertEqual(rejected_status, 503)


if __name__ == "__main__":
    unittest.main()
