"""Spielmodus-Regeln (Parität zu Swift)."""

MODES = {
    "box": {
        "shrink": True,
        "fall": True,
        "gloves": True,
        "blaster": False,
        "crown_knockouts": True,
        "min_scale": 0.12,
        "label_de": "Box / Schubsen",
    },
    "block": {
        "shrink": True,
        "fall": False,
        "gloves": False,
        "blaster": True,
        "crown_knockouts": False,
        "min_scale": 0.12,
        "label_de": "Schießen",
    },
    "colorFight": {
        "shrink": False,
        "fall": False,
        "gloves": False,
        "blaster": True,
        "crown_knockouts": False,
        "min_scale": 1.0,
        "label_de": "Farbkampf",
        "duration": 120,
    },
}

def rules(mode: str) -> dict:
    return MODES.get(mode, MODES["box"])
