from __future__ import annotations

import math
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.metrics import dp
from kivy.properties import NumericProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget


class GlassPanel(BoxLayout):
    alpha = NumericProperty(0.38)
    radius = NumericProperty(dp(22))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = kwargs.get("orientation", "vertical")
        self.padding = dp(16)
        self.spacing = dp(10)
        with self.canvas.before:
            self._fill = Color(0.12, 0.16, 0.26, self.alpha)
            self._bg = RoundedRectangle(radius=[self.radius] * 4)
            self._edge = Color(0.55, 0.9, 1.0, min(0.6, self.alpha + 0.25))
            self._line = Line(width=1.4, rounded_rectangle=(0, 0, 10, 10, self.radius))
            # soft rainbow edge hint
            self._edge2 = Color(0.9, 0.4, 1.0, 0.12)
            self._line2 = Line(width=2.0, rounded_rectangle=(0, 0, 10, 10, self.radius))
        self.bind(pos=self._sync, size=self._sync, alpha=self._on_alpha, radius=self._sync)

    def _on_alpha(self, *_):
        self._fill.a = self.alpha
        self._edge.a = min(0.6, self.alpha + 0.25)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size
        x, y, w, h = self.x, self.y, self.width, self.height
        r = self.radius
        self._line.rounded_rectangle = (x, y, w, h, r)
        self._line2.rounded_rectangle = (x + 1, y + 1, max(0, w - 2), max(0, h - 2), r)


class NeonBG(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._t = 0.0
        self._animated = True
        Clock.schedule_interval(self._tick, 1 / 30)
        self.bind(pos=self._redraw, size=self._redraw)

    def set_animated(self, value: bool):
        self._animated = value

    def _tick(self, dt):
        if self._animated:
            self._t += dt
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        with self.canvas:
            Color(0.01, 0.01, 0.03, 1)
            RoundedRectangle(pos=self.pos, size=self.size)
            palette = [
                (0.0, 0.9, 1.0),
                (0.65, 0.2, 1.0),
                (1.0, 0.25, 0.7),
                (0.2, 1.0, 0.55),
                (1.0, 0.55, 0.15),
            ]
            for i, (r, g, b) in enumerate(palette * 4):
                x = self.x + self.width * (0.12 + 0.76 * abs(math.sin(self._t * 0.35 + i * 0.7)))
                y = self.y + self.height * (0.1 + 0.8 * abs(math.cos(self._t * 0.28 + i * 0.9)))
                rad = dp(36 + (i % 5) * 16)
                Color(r, g, b, 0.11)
                Ellipse(pos=(x - rad, y - rad), size=(rad * 2, rad * 2))


class BallWidget(Widget):
    face = NumericProperty(0)
    pattern = NumericProperty(0)
    team_rgb = ListProperty([0.0, 0.85, 1.0])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._draw, size=self._draw, face=self._draw, pattern=self._draw, team_rgb=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        if self.width < 4 or self.height < 4:
            return
        cx = self.center_x
        cy = self.center_y
        r = min(self.width, self.height) * 0.45
        with self.canvas:
            Color(*self.team_rgb, 0.95)
            Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
            # pattern rings
            rings = int(self.pattern) % 4 + 1
            for i in range(rings):
                rr = r * (0.35 + i * 0.18)
                Color(1, 1, 1, 0.22)
                Line(circle=(cx, cy, rr), width=1.2)
            # eyes
            eye_off = r * (0.22 + (int(self.face) % 3) * 0.04)
            eye_y = cy + r * 0.15
            Color(0, 0, 0, 0.9)
            Ellipse(pos=(cx - eye_off - 3, eye_y - 3), size=(6, 6))
            Ellipse(pos=(cx + eye_off - 3, eye_y - 3), size=(6, 6))
            # highlight
            Color(1, 1, 1, 0.35)
            Ellipse(pos=(cx - r * 0.45, cy + r * 0.15), size=(r * 0.35, r * 0.22))
