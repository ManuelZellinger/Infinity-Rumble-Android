from __future__ import annotations
from pathlib import Path
from kivy.storage.jsonstore import JsonStore

_STORE = JsonStore(str(Path.home() / ".infinity_rumble_android.json"))

DEFAULTS = {
    "glass_alpha": 0.38,
    "glass_blur": 0.55,
    "glass_interactive": True,
    "glass_tint": False,
    "auto_focus": True,
    "auto_shoot": False,
    "language": "de",
    "theme": "dark",
    "sound": True,
    "music": True,
    "particles": True,
    "tracers": True,
    "joystick_size": 1.0,
    "camera_mode": 0,
    "first_name": "",
    "last_name": "",
    "face_id": 0,
    "pattern_id": 0,
    "friends": [],
    "selected_friends": [],
    "last_mode": "box",
    "last_lobby": "onlineOnly",
    "team_count": 2,
    "per_team": 3,
    "server_url": "wss://example.com/rumble",
}

def load() -> dict:
    data = dict(DEFAULTS)
    if _STORE.exists("settings"):
        data.update(_STORE.get("settings"))
    return data

def save(data: dict) -> None:
    _STORE.put("settings", **data)
