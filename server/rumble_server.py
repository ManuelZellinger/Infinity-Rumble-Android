#!/usr/bin/env python3
"""Minimal Cross-Play lobby server for Infinity Rumble (iOS + Android).

Install: pip install websockets
Run:     python server/rumble_server.py
Clients: wss not included — use ws://HOST:8765 for LAN tests.
"""
from __future__ import annotations

import asyncio
import json
import uuid
from typing import Any

try:
    import websockets
    from websockets.server import WebSocketServerProtocol
except ImportError:
    raise SystemExit("pip install websockets")

clients: dict[str, dict[str, Any]] = {}


async def broadcast(msg: dict, exclude: str | None = None) -> None:
    raw = json.dumps(msg)
    dead = []
    for cid, info in clients.items():
        if cid == exclude:
            continue
        try:
            await info["ws"].send(raw)
        except Exception:
            dead.append(cid)
    for d in dead:
        clients.pop(d, None)


async def handler(ws: WebSocketServerProtocol) -> None:
    cid = str(uuid.uuid4())[:8]
    clients[cid] = {"ws": ws, "name": "?", "platform": "?", "buckets": 0}
    await ws.send(json.dumps({"type": "welcome", "payload": {"sessionId": cid}}))

    try:
        async for raw in ws:
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            t = msg.get("type")
            p = msg.get("payload") or {}
            if t == "hello":
                clients[cid].update({
                    "name": p.get("name", "?"),
                    "platform": p.get("platform", "?"),
                    "buckets": p.get("buckets", 0),
                    "playerId": p.get("playerId", cid),
                })
                roster = [
                    {
                        "id": i,
                        "name": c.get("name"),
                        "platform": c.get("platform"),
                        "buckets": c.get("buckets"),
                    }
                    for i, c in clients.items()
                ]
                await broadcast({"type": "roster", "payload": {"players": roster}})
            elif t == "join":
                await broadcast({"type": "event", "payload": {"kind": "join", "from": cid, **p}})
            elif t == "input":
                await broadcast({"type": "state", "payload": {"from": cid, **p}}, exclude=None)
    finally:
        clients.pop(cid, None)
        await broadcast({"type": "event", "payload": {"kind": "leave", "from": cid}})


async def main() -> None:
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("Infinity Rumble Cross-Play server on ws://0.0.0.0:8765")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
