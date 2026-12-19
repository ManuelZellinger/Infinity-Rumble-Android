# Infinity Rumble (Android / Python)

Python client aimed at Android via **Kivy** / Buildozer.

Unlike Apple Liquid Glass, this stack **can** expose continuous transparency and blur strength in Settings — because the glass is simulated (blur + translucent overlays).

## Run (desktop test)
```bash
pip install -r requirements.txt
python main.py
```

## Android build
```bash
buildozer android debug
```

## Glass settings
- `glass_alpha` (0.15–0.85)
- `glass_blur` (logical strength 0–1)
- Theme light / dark
