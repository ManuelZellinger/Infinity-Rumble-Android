from __future__ import annotations

from pathlib import Path
from kivy.storage.jsonstore import JsonStore

_STORE = JsonStore(str(Path.home() / ".infinity_rumble_android.json"))

DEFAULTS = {
    "glass_alpha": 0.38,
    "glass_blur": 0.55,
    "auto_focus": True,
    "auto_shoot": False,
    "language": "de",
    "theme": "dark",
    "sound": True,
    "music": True,
    "particles": True,
    "tracers": True,
    "joystick_size": 1.0,
    "first_name": "",
    "last_name": "",
    "face_id": 0,
    "pattern_id": 0,
    "friends": [],
    "last_mode": "box",
    "team_count": 2,
    "per_team": 3,
}


def load() -> dict:
    if not _STORE.exists("settings"):
        return dict(DEFAULTS)
    data = dict(DEFAULTS)
    data.update(_STORE.get("settings"))
    return data


def save(data: dict) -> None:
    _STORE.put("settings", **data)
