from __future__ import annotations
from pathlib import Path
from kivy.storage.jsonstore import JsonStore
import random
import string

_STORE = JsonStore(str(Path.home() / ".infinity_rumble_android.json"))

def _gen_id() -> str:
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(random.choice(chars) for _ in range(8))

DEFAULTS = {
    "glass_alpha": 0.38,
    "glass_blur": 0.55,
    "glass_interactive": True,
    "glass_tint": False,
    "auto_focus": True,
    "auto_shoot": False,
    "language": "de",
    "theme": "dark",
    "particles": True,
    "tracers": True,
    "joystick_size": 1.0,
    "camera_mode": 0,
    "first_name": "",
    "last_name": "",
    "player_id": "",
    "paint_buckets": 0,
    "face_id": 0,
    "pattern_id": 0,
    "friends": [],
    "selected_friends": [],
    "last_mode": "box",
    "last_lobby": "onlineOnly",
    "team_count": 2,
    "per_team": 3,
}

def load() -> dict:
    data = dict(DEFAULTS)
    if _STORE.exists("settings"):
        data.update(_STORE.get("settings"))
    if not data.get("player_id"):
        data["player_id"] = _gen_id()
        save(data)
    return data

def save(data: dict) -> None:
    _STORE.put("settings", **data)
