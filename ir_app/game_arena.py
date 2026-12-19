"""Arena: direction-locked roll, mode rules, gloves, crown, autofocus."""
from __future__ import annotations

import math
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle, InstructionGroup
from kivy.uix.widget import Widget
from kivy.metrics import dp

from .game_modes import rules as mode_rules


class ArenaWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.mode = "box"
        self.auto_shoot = False
        self.auto_focus = True
        self.tracers = True
        self.face = 0
        self.pattern = 0
        self.facing = 0.0
        self.throttle = 0.0
        self.turn = 0.0
        self.px = 0.5
        self.py = 0.5
        self.arena_scale = 1.0
        self.knockouts = 0
        self._bullets = []
        self._last_fire = 0.0
        self._t = 0.0
        self._brake_t = 0.0
        self._ig = InstructionGroup()
        self.canvas.add(self._ig)
        Clock.schedule_interval(self._tick, 1 / 60)
        self.bind(pos=self._redraw, size=self._redraw)

    def configure(self, auto_shoot=False, tracers=True, face=0, pattern=0, mode="box", auto_focus=True):
        self.auto_shoot = auto_shoot
        self.tracers = tracers
        self.face = face
        self.pattern = pattern
        self.mode = mode
        self.auto_focus = auto_focus
        self.arena_scale = 1.0

    def set_move(self, dx, dy):
        """dx = turn, dy = forward (direction locked)."""
        self.turn = max(-1.0, min(1.0, dx))
        self.throttle = max(-1.0, min(1.0, dy))

    def primary(self):
        r = mode_rules(self.mode)
        if r["gloves"]:
            self._shove()
        else:
            self._fire()

    def _shove(self):
        self.knockouts += 1
        # impulse along facing
        self.px += math.cos(self.facing) * 0.03
        self.py += math.sin(self.facing) * 0.03

    def _fire(self):
        import time
        now = time.time()
        if now - self._last_fire < 0.22:
            return
        self._last_fire = now
        sp = 0.9
        self._bullets.append({
            "x": self.px, "y": self.py,
            "vx": math.cos(self.facing) * sp,
            "vy": math.sin(self.facing) * sp,
            "life": 0.45,
        })

    def _tick(self, dt):
        self._t += dt
        r = mode_rules(self.mode)
        self.facing += self.turn * 0.09

        if self.auto_focus:
            if abs(self.turn) < 0.08:
                self.turn *= 0.92
            self._brake_t += dt
            if self._brake_t > 2.5 and abs(self.throttle) > 0.5:
                self.throttle *= 0.85
                self._brake_t = 0.0

        # direction-locked
        speed = 0.35 * dt * 60
        self.px += math.cos(self.facing) * self.throttle * speed * 0.02
        self.py += math.sin(self.facing) * self.throttle * speed * 0.02
        self.px = max(0.05, min(0.95, self.px))
        self.py = max(0.05, min(0.95, self.py))

        if r["shrink"]:
            self.arena_scale = max(r["min_scale"], self.arena_scale - 0.00008)

        if r["fall"]:
            half = 0.42 * self.arena_scale
            if abs(self.px - 0.5) > half or abs(self.py - 0.5) > half * 0.75:
                self.px, self.py = 0.5, 0.5

        for b in self._bullets:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["life"] -= dt
        self._bullets = [b for b in self._bullets if b["life"] > 0]

        if self.auto_shoot and r["blaster"] and abs(self.throttle) > 0.2:
            self._fire()

        self._redraw()

    def _redraw(self, *_):
        self._ig.clear()
        if self.width < 8:
            return
        r = mode_rules(self.mode)
        # bg
        self._ig.add(Color(0.01, 0.01, 0.04, 1))
        self._ig.add(RoundedRectangle(pos=self.pos, size=self.size))

        cx = self.x + self.width * 0.5
        cy = self.y + self.height * 0.5
        aw = self.width * 0.8 * self.arena_scale
        ah = self.height * 0.45 * self.arena_scale
        self._ig.add(Color(0.0, 0.9, 1.0, 0.75))
        self._ig.add(Line(width=2, rounded_rectangle=(cx - aw / 2, cy - ah / 2, aw, ah, dp(20))))

        px = self.x + self.px * self.width
        py = self.y + self.py * self.height
        rad = dp(22)

        # ball
        self._ig.add(Color(0.55, 0.1, 0.95, 1))
        self._ig.add(Ellipse(pos=(px - rad, py - rad), size=(rad * 2, rad * 2)))
        # visor face
        self._ig.add(Color(0.05, 0.05, 0.08, 0.95))
        self._ig.add(RoundedRectangle(pos=(px - rad * 0.55, py - rad * 0.1), size=(rad * 1.1, rad * 0.5), radius=[dp(4)] * 4))
        self._ig.add(Color(0.0, 1.0, 1.0, 1))
        self._ig.add(Ellipse(pos=(px - 10, py + 2), size=(7, 4)))
        self._ig.add(Ellipse(pos=(px + 3, py + 2), size=(7, 4)))

        # gloves
        if r["gloves"]:
            gr = dp(10)
            self._ig.add(Color(0.15, 0.55, 1.0, 1))
            ox = math.cos(self.facing + 1.2) * rad * 1.2
            oy = math.sin(self.facing + 1.2) * rad * 1.2
            self._ig.add(Ellipse(pos=(px + ox - gr, py + oy - gr), size=(gr * 2, gr * 2)))
            ox2 = math.cos(self.facing - 1.2) * rad * 1.2
            oy2 = math.sin(self.facing - 1.2) * rad * 1.2
            self._ig.add(Ellipse(pos=(px + ox2 - gr, py + oy2 - gr), size=(gr * 2, gr * 2)))

        # crown if knockouts
        if r["crown_knockouts"] and self.knockouts > 0:
            self._ig.add(Color(1.0, 0.8, 0.1, 1))
            self._ig.add(RoundedRectangle(pos=(px - 14, py + rad + 2), size=(28, 8), radius=[2] * 4))

        # aim
        self._ig.add(Color(1, 1, 1, 0.7))
        self._ig.add(Line(points=[px, py, px + math.cos(self.facing) * 36, py + math.sin(self.facing) * 36], width=1.5))

        for b in self._bullets:
            bx = self.x + b["x"] * self.width
            by = self.y + b["y"] * self.height
            self._ig.add(Color(1, 0.2, 0.2, 0.9))
            self._ig.add(Ellipse(pos=(bx - 4, by - 4), size=(8, 8)))
