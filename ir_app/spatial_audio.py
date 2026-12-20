"""Directional SFX helper — pan fallback when no platform spatializer."""
from __future__ import annotations

def pan_from_offset(dx: float, max_range: float = 200.0) -> float:
    if max_range <= 0:
        return 0.0
    p = dx / max_range
    return max(-1.0, min(1.0, p))


SFX = {
    "click": "01_ui_neon_glass_click_mono_source_48k_24bit.wav",
    "blaster": "04_energy_blaster_shot_mono_source_48k_24bit.wav",
    "punch": "05_boxing_glove_punch_neon_spark_mono_source_48k_24bit.wav",
    "burst": "08_ball_burst_cartoon_energy_mono_source_48k_24bit.wav",
    "victory": "11_victory_triumphant_synth_stinger_mono_source_48k_24bit.wav",
}
