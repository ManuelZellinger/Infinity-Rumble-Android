from __future__ import annotations

import math
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.uix.widget import Widget


class ArenaWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.px = 0.5
        self.py = 0.5
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.arena_scale = 1.0
        self.auto_shoot = False
        self.tracers = True
        self.face = 0
        self.pattern = 0
        self.bullets = []  # list of dicts
        self.tracer_lines = []
        self._touch_id = None
        self._fire_cd = 0.0
        Clock.schedule_interval(self._update, 1 / 60)
        self.bind(pos=self._redraw, size=self._redraw)

    def configure(self, auto_shoot=False, tracers=True, face=0, pattern=0):
        self.auto_shoot = auto_shoot
        self.tracers = tracers
        self.face = face
        self.pattern = pattern
        self.px = 0.5
        self.py = 0.5
        self.arena_scale = 1.0
        self.bullets.clear()
        self.tracer_lines.clear()

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        # left half = move, right = shoot
        if touch.x < self.center_x:
            self._touch_id = touch.uid
            self._aim_from_touch(touch)
        else:
            self._fire()
        return True

    def on_touch_move(self, touch):
        if touch.uid == self._touch_id:
            self._aim_from_touch(touch)
            return True
        return False

    def on_touch_up(self, touch):
        if touch.uid == self._touch_id:
            self._touch_id = None
            self.vx = 0
            self.vy = 0
            return True
        return False

    def _aim_from_touch(self, touch):
        dx = (touch.x - self.x) / max(self.width, 1) - self.px
        dy = (touch.y - self.y) / max(self.height, 1) - self.py
        length = math.hypot(dx, dy) or 1
        self.vx = max(-1, min(1, dx / 0.25))
        self.vy = max(-1, min(1, dy / 0.25))
        self.angle = math.atan2(dy, dx)

    def _fire(self):
        if self._fire_cd > 0:
            return
        self._fire_cd = 0.22
        speed = 0.9
        self.bullets.append({
            "x": self.px,
            "y": self.py,
            "vx": math.cos(self.angle) * speed,
            "vy": math.sin(self.angle) * speed,
            "life": 0.5,
        })
        if self.tracers:
            self.tracer_lines.append({
                "x0": self.px,
                "y0": self.py,
                "x1": self.px + math.cos(self.angle) * 0.25,
                "y1": self.py + math.sin(self.angle) * 0.25,
                "life": 0.35,
            })
        # recoil
        self.vx -= math.cos(self.angle) * 0.15
        self.vy -= math.sin(self.angle) * 0.15

    def _update(self, dt):
        self._fire_cd = max(0.0, self._fire_cd - dt)
        self.px = max(0.12, min(0.88, self.px + self.vx * dt * 0.55))
        self.py = max(0.18, min(0.82, self.py + self.vy * dt * 0.55))
        self.arena_scale = max(0.45, self.arena_scale - dt * 0.01)
        if self.auto_shoot and (abs(self.vx) + abs(self.vy)) > 0.2:
            self._fire()
        for b in self.bullets:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["life"] -= dt
        self.bullets = [b for b in self.bullets if b["life"] > 0]
        for t in self.tracer_lines:
            t["life"] -= dt
        self.tracer_lines = [t for t in self.tracer_lines if t["life"] > 0]
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        with self.canvas:
            Color(0.02, 0.02, 0.05, 1)
            Rectangle(pos=self.pos, size=self.size)
            # arena
            aw = self.width * 0.8 * self.arena_scale
            ah = self.height * 0.5 * self.arena_scale
            ax = self.center_x - aw / 2
            ay = self.center_y - ah / 2
            Color(0.0, 0.85, 1.0, 0.55)
            Line(rectangle=(ax, ay, aw, ah), width=2)
            Color(0.0, 0.85, 1.0, 0.05)
            Rectangle(pos=(ax, ay), size=(aw, ah))
            # tracers
            for t in self.tracer_lines:
                Color(1, 0.2, 0.2, max(0, t["life"]))
                Line(
                    points=[
                        self.x + t["x0"] * self.width,
                        self.y + t["y0"] * self.height,
                        self.x + t["x1"] * self.width,
                        self.y + t["y1"] * self.height,
                    ],
                    width=2,
                )
            # bullets
            for b in self.bullets:
                Color(1, 0.15, 0.15, 0.95)
                r = 6
                Ellipse(pos=(self.x + b["x"] * self.width - r, self.y + b["y"] * self.height - r), size=(r * 2, r * 2))
            # player
            pr = 18
            px = self.x + self.px * self.width
            py = self.y + self.py * self.height
            Color(0.0, 0.85, 1.0, 0.95)
            Ellipse(pos=(px - pr, py - pr), size=(pr * 2, pr * 2))
            Color(1, 1, 1, 0.35)
            Ellipse(pos=(px - pr * 0.4, py + pr * 0.1), size=(pr * 0.45, pr * 0.3))
