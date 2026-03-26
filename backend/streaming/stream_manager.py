from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncGenerator
from typing import Any


class StreamManager:
    def __init__(self) -> None:
        self.queue: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()

    async def send(self, message: dict[str, Any]) -> None:
        await self.queue.put(message)

    async def close(self) -> None:
        await self.queue.put(None)

    async def sse_events(self) -> AsyncGenerator[str, None]:
        while True:
            item = await self.queue.get()
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"
