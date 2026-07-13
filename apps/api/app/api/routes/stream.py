from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from app.core.security import decode_token

router = APIRouter()


@router.get("/events")
async def stream_events(request: Request, access_token: str = Query(...)) -> StreamingResponse:
    payload = decode_token(access_token)
    if payload.get("type") != "access":
        raise ValueError("Invalid access token.")
    hub = request.app.state.realtime_hub
    queue = hub.subscribe()

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=15)
                except asyncio.TimeoutError:
                    yield "event: ping\ndata: {}\n\n"
                    continue
                payload_data = json.loads(message)
                yield f"event: {payload_data['event']}\ndata: {json.dumps(payload_data['payload'], ensure_ascii=True)}\n\n"
        finally:
            hub.unsubscribe(queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
