# Android Spatial Audio

- Prefer **mono** game SFX
- Android 10+ `Spatializer` when device supports it
- Else stereo pan by direction: left/right from action vs camera

```python
# Kivy / pyjnius sketch: use SoundLoader + pan
# pan = clamp(dx / max_range, -1, 1)
```

Same asset names as iOS mono pack.
