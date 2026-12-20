"""Shared wire format with Infinity-Rumble-Swift (Cross-Play)."""
from __future__ import annotations

import json
import threading
from typing import Any, Callable, Optional

try:
    import websocket  # websocket-client
except ImportError:
    websocket = None  # type: ignore


def encode(msg_type: str, payload: dict) -> str:
    return json.dumps({"type": msg_type, "payload": payload}, separators=(",", ":"))


def decode(raw: str) -> Optional[dict]:
    try:
        return json.loads(raw)
    except Exception:
        return None


def hello(player_id: str, name: str, buckets: int, platform: str = "android") -> str:
    return encode("hello", {
        "platform": platform,
        "playerId": player_id,
        "name": name,
        "buckets": buckets,
        "version": "1.0",
    })


def join(mode: str, lobby: str, team_count: int, per_team: int, room: str | None = None) -> str:
    p: dict[str, Any] = {
        "mode": mode,
        "lobby": lobby,
        "teamCount": team_count,
        "perTeam": per_team,
    }
    if room:
        p["room"] = room
    return encode("join", p)


def input_msg(turn: float, throttle: float, action: str, seq: int) -> str:
    return encode("input", {
        "turn": turn,
        "throttle": throttle,
        "action": action,
        "seq": seq,
    })


class CrossPlayClient:
    def __init__(self, on_message: Callable[[dict], None] | None = None):
        self.on_message = on_message
        self.ws = None
        self.connected = False
        self.seq = 0

    def connect(self, url: str) -> bool:
        if websocket is None:
            return False

        def _on_msg(ws, message):
            data = decode(message)
            if data and self.on_message:
                self.on_message(data)

        def _on_open(ws):
            self.connected = True

        def _on_close(ws, *args):
            self.connected = False

        def run():
            self.ws = websocket.WebSocketApp(
                url,
                on_message=_on_msg,
                on_open=_on_open,
                on_close=_on_close,
            )
            self.ws.run_forever()

        threading.Thread(target=run, daemon=True).start()
        return True

    def send_raw(self, text: str) -> None:
        if self.ws and self.connected:
            try:
                self.ws.send(text)
            except Exception:
                pass

    def send_hello(self, player_id: str, name: str, buckets: int, platform: str = "android") -> None:
        self.send_raw(hello(player_id, name, buckets, platform))

    def send_join(self, mode: str, lobby: str, team_count: int, per_team: int) -> None:
        self.send_raw(join(mode, lobby, team_count, per_team))

    def send_input(self, turn: float, throttle: float, action: str = "none") -> None:
        self.seq += 1
        self.send_raw(input_msg(turn, throttle, action, self.seq))
