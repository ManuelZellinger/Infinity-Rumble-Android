"""
Apple-inspired Liquid Glass clone for Kivy (Android).

Not the real iOS 26 material — a visual/physical approximation:
- multi-layer translucent fills (depth)
- soft outer glow + chromatic (RGB-shifted) edge
- top specular band (light reflection)
- optional inner highlight
- interactive press: scale + brighter specular
- user-controlled alpha ("transparency") and blur strength
"""
from __future__ import annotations

import math
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Line, Ellipse, InstructionGroup
from kivy.metrics import dp
from kivy.properties import NumericProperty, BooleanProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import ButtonBehavior
from kivy.uix.widget import Widget


class LiquidGlassPanel(BoxLayout):
    """Container with cloned Liquid Glass background."""

    # User settings
    glass_alpha = NumericProperty(0.38)      # overall transparency 0.15–0.85
    blur_strength = NumericProperty(0.55)    # 0–1 → layer spread / glow
    interactive = BooleanProperty(True)
    tint_rgb = ListProperty([0.35, 0.75, 0.95])  # optional accent tint
    use_tint = BooleanProperty(False)
    corner_radius = NumericProperty(dp(22))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = kwargs.get("orientation", "vertical")
        self.padding = kwargs.get("padding", dp(16))
        self.spacing = kwargs.get("spacing", dp(10))
        self._pressed = False
        self._spec_phase = 0.0

        self._ig = InstructionGroup()
        self.canvas.before.add(self._ig)
        self.bind(
            pos=self._redraw,
            size=self._redraw,
            glass_alpha=self._redraw,
            blur_strength=self._redraw,
            tint_rgb=self._redraw,
            use_tint=self._redraw,
            corner_radius=self._redraw,
        )
        Clock.schedule_interval(self._shimmer, 1 / 30)

    def _shimmer(self, dt):
        if self.blur_strength < 0.05:
            return
        self._spec_phase = (self._spec_phase + dt * 0.7) % (math.pi * 2)
        self._redraw()

    def _redraw(self, *_):
        self._ig.clear()
        if self.width < 4 or self.height < 4:
            return

        x, y, w, h = self.x, self.y, self.width, self.height
        r = float(self.corner_radius)
        a = float(self.glass_alpha)
        b = float(self.blur_strength)
        press = 1.08 if self._pressed else 1.0

        # --- outer soft glow (blur proxy) ---
        glow_spread = dp(6) + dp(14) * b
        for i, ga in enumerate((0.04 * b, 0.07 * b, 0.1 * b)):
            pad = glow_spread * (1 - i / 3)
            self._ig.add(Color(0.4, 0.75, 1.0, ga * a * press))
            self._ig.add(RoundedRectangle(
                pos=(x - pad, y - pad),
                size=(w + pad * 2, h + pad * 2),
                radius=[r + pad] * 4,
            ))

        # --- depth layers (stacked translucency) ---
        base_rgb = (0.10, 0.12, 0.18)
        if self.use_tint and len(self.tint_rgb) >= 3:
            tr, tg, tb = self.tint_rgb[:3]
            base_rgb = (
                base_rgb[0] * 0.55 + tr * 0.45,
                base_rgb[1] * 0.55 + tg * 0.45,
                base_rgb[2] * 0.55 + tb * 0.45,
            )

        layers = [
            (0.0, 0.0, a * 0.55),
            (dp(1), dp(1), a * 0.35),
            (dp(2.5), dp(2.5), a * 0.22),
        ]
        for ox, oy, la in layers:
            self._ig.add(Color(base_rgb[0], base_rgb[1], base_rgb[2], la))
            self._ig.add(RoundedRectangle(
                pos=(x + ox, y + oy),
                size=(max(0, w - ox * 2), max(0, h - oy * 2)),
                radius=[max(0, r - ox)] * 4,
            ))

        # --- top specular band (light reflection) ---
        spec_h = max(dp(10), h * 0.28)
        shimmer = 0.12 + 0.08 * math.sin(self._spec_phase)
        self._ig.add(Color(1, 1, 1, (0.14 + shimmer) * a * press))
        self._ig.add(RoundedRectangle(
            pos=(x + dp(3), y + h - spec_h - dp(2)),
            size=(max(0, w - dp(6)), spec_h),
            radius=[r * 0.6, r * 0.6, dp(4), dp(4)],
        ))

        # small specular dot (upper-left)
        dot = dp(10) + dp(6) * b
        self._ig.add(Color(1, 1, 1, 0.22 * a * press))
        self._ig.add(Ellipse(
            pos=(x + dp(10), y + h - dp(18) - dot),
            size=(dot, dot * 0.55),
        ))

        # --- chromatic / rainbow edge (R, G, B shifted strokes) ---
        edge_a = min(0.55, 0.2 + a * 0.45) * press
        # red-ish outer
        self._ig.add(Color(1.0, 0.45, 0.55, edge_a * 0.35))
        self._ig.add(Line(width=1.6, rounded_rectangle=(x - 0.8, y - 0.8, w + 1.6, h + 1.6, r)))
        # cyan main
        self._ig.add(Color(0.45, 0.9, 1.0, edge_a))
        self._ig.add(Line(width=1.3, rounded_rectangle=(x, y, w, h, r)))
        # purple inner shift
        self._ig.add(Color(0.75, 0.4, 1.0, edge_a * 0.4))
        self._ig.add(Line(width=1.0, rounded_rectangle=(x + 1.2, y + 1.2, max(0, w - 2.4), max(0, h - 2.4), max(0, r - 1))))

        # white hairline
        self._ig.add(Color(1, 1, 1, 0.18 * a))
        self._ig.add(Line(width=0.8, rounded_rectangle=(x + 2, y + 2, max(0, w - 4), max(0, h - 4), max(0, r - 2))))

    # Optional press feedback when used as tappable panel
    def on_touch_down(self, touch):
        if self.interactive and self.collide_point(*touch.pos):
            self._pressed = True
            self._redraw()
            if self.interactive:
                Animation(opacity=0.92, d=0.08).start(self)
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._pressed:
            self._pressed = False
            self._redraw()
            Animation(opacity=1.0, d=0.12).start(self)
        return super().on_touch_up(touch)


class LiquidGlassButton(ButtonBehavior, BoxLayout):
    """Menu / action button with Liquid Glass clone + press scale."""

    glass_alpha = NumericProperty(0.4)
    blur_strength = NumericProperty(0.55)
    corner_radius = NumericProperty(dp(18))
    tint_rgb = ListProperty([0.2, 0.7, 0.95])
    use_tint = BooleanProperty(False)

    def __init__(self, **kwargs):
        self._label_text = kwargs.pop("text", "")
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.padding = (dp(18), dp(14))
        self.size_hint_y = kwargs.get("size_hint_y", None)
        if self.size_hint_y is None and "height" not in kwargs:
            self.height = dp(52)
        self._pressed = False
        self._ig = InstructionGroup()
        self.canvas.before.add(self._ig)
        from kivy.uix.label import Label
        self._lbl = Label(text=self._label_text, color=(1, 1, 1, 0.95), bold=True)
        self.add_widget(self._lbl)
        self.bind(pos=self._redraw, size=self._redraw, glass_alpha=self._redraw, blur_strength=self._redraw)

    def set_text(self, t: str):
        self._lbl.text = t

    def _redraw(self, *_):
        self._ig.clear()
        if self.width < 4:
            return
        x, y, w, h = self.x, self.y, self.width, self.height
        r = float(self.corner_radius)
        a = float(self.glass_alpha)
        b = float(self.blur_strength)
        press = 1.1 if self._pressed else 1.0

        # glow
        pad = dp(4) + dp(8) * b
        self._ig.add(Color(0.3, 0.7, 1.0, 0.08 * b * a * press))
        self._ig.add(RoundedRectangle(pos=(x - pad, y - pad), size=(w + pad * 2, h + pad * 2), radius=[r + pad] * 4))

        rgb = (0.11, 0.14, 0.22)
        if self.use_tint:
            tr, tg, tb = self.tint_rgb[:3]
            rgb = (rgb[0] * 0.5 + tr * 0.5, rgb[1] * 0.5 + tg * 0.5, rgb[2] * 0.5 + tb * 0.5)

        self._ig.add(Color(rgb[0], rgb[1], rgb[2], a * 0.75 * press))
        self._ig.add(RoundedRectangle(pos=(x, y), size=(w, h), radius=[r] * 4))

        # specular
        self._ig.add(Color(1, 1, 1, 0.16 * a * press))
        self._ig.add(RoundedRectangle(
            pos=(x + dp(3), y + h * 0.55),
            size=(max(0, w - dp(6)), h * 0.35),
            radius=[r * 0.5, r * 0.5, dp(3), dp(3)],
        ))

        # chromatic edge
        self._ig.add(Color(1.0, 0.5, 0.6, 0.2 * a))
        self._ig.add(Line(width=1.2, rounded_rectangle=(x - 0.5, y - 0.5, w + 1, h + 1, r)))
        self._ig.add(Color(0.5, 0.95, 1.0, 0.45 * a * press))
        self._ig.add(Line(width=1.2, rounded_rectangle=(x, y, w, h, r)))
        self._ig.add(Color(0.8, 0.4, 1.0, 0.25 * a))
        self._ig.add(Line(width=0.9, rounded_rectangle=(x + 1, y + 1, max(0, w - 2), max(0, h - 2), max(0, r - 1))))

    def on_press(self):
        self._pressed = True
        self._redraw()
        Animation(opacity=0.9, d=0.06).start(self)

    def on_release(self):
        self._pressed = False
        self._redraw()
        Animation(opacity=1.0, d=0.1).start(self)
