# Infinity Rumble — Android (Python / Kivy)

Same feature set as the Apple Swift repo, built for **Android** with **Python + Kivy**.

| Area | Implementation |
|------|----------------|
| UI | Kivy |
| Glass | Simulated (alpha + blur strength **sliders** — possible here, not on Apple Liquid Glass) |
| QR generate | `qrcode` library → PNG texture |
| QR scan | Placeholder (camera permissions + zxing via pyjnius later) |
| Arena | Kivy Canvas |
| Storage | JsonStore |
| Multiplayer | websocket-client stub |

Sister repo (Apple / Swift): [Infinity-Rumble-Swift](https://github.com/ManuelZellinger/Infinity-Rumble-Swift)

```bash
pip install -r requirements.txt
python main.py
```
