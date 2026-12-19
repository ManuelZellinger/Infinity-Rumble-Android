# Platform notes — Android vs Apple

Infinity Rumble Android mirrors **game features** of the Swift app. These **Apple-only** system APIs have **no equivalent** and are intentionally not faked as “Siri”:

| Apple API | Android approach |
|-----------|------------------|
| App Intents / Siri / Shortcuts | — (use launcher shortcuts / notification actions later) |
| TipKit | In-app Label tips only |
| NSUserActivity Handoff | — |
| Game Center matchmaking | Own WebSocket server |
| System Liquid Glass | **Python clone** (`liquid_glass.py`) with alpha/blur sliders |
| UIKit Haptics | Optional `plyer` vibration later |
| Core Image QR | `qrcode` + Pillow |
| AVFoundation QR scan | Manual paste / future CameraX via pyjnius |

Shared product features: Home, Friends, QR payload format, ball face/pattern, play modes, teams, auto-shoot, tracers, settings, arena loop.
