"""Infinity Rumble – Python/Kivy client (Android-oriented).
Glass is simulated; alpha + blur strength are user-adjustable.
"""
from __future__ import annotations

import json
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.metrics import dp
from kivy.properties import NumericProperty, StringProperty, BooleanProperty, ObjectProperty
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

STORE = JsonStore(str(Path.home() / ".infinity_rumble_android.json"))


def load_settings() -> dict:
    if STORE.exists("settings"):
        return STORE.get("settings")
    return {
        "glass_alpha": 0.35,
        "glass_blur": 0.6,
        "auto_focus": True,
        "auto_shoot": False,
        "language": "de",
        "theme": "dark",
        "sound": True,
        "music": True,
    }


def save_settings(data: dict) -> None:
    STORE.put("settings", **data)


class GlassPanel(BoxLayout):
    """Simulated liquid glass: translucent rounded panel + soft border."""

    alpha = NumericProperty(0.35)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.padding = dp(16)
        self.spacing = dp(10)
        self.orientation = "vertical"
        with self.canvas.before:
            self._c = Color(0.15, 0.18, 0.28, self.alpha)
            self._bg = RoundedRectangle(radius=[dp(22)] * 4)
            self._border = Color(0.6, 0.9, 1.0, min(0.55, self.alpha + 0.2))
            self._line = Line(width=1.2, rounded_rectangle=(0, 0, 10, 10, dp(22)))
        self.bind(pos=self._sync, size=self._sync, alpha=self._on_alpha)

    def _on_alpha(self, *_):
        self._c.a = self.alpha
        self._border.a = min(0.55, self.alpha + 0.2)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size
        x, y = self.pos
        w, h = self.size
        self._line.rounded_rectangle = (x, y, w, h, dp(22))


class NeonBG(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._t = 0.0
        Clock.schedule_interval(self._tick, 1 / 30)
        self.bind(pos=self._redraw, size=self._redraw)

    def _tick(self, dt):
        self._t += dt
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        with self.canvas:
            Color(0, 0, 0, 1)
            RoundedRectangle(pos=self.pos, size=self.size)
            colors = [
                (0.0, 0.9, 1.0),
                (0.7, 0.2, 1.0),
                (1.0, 0.3, 0.7),
                (0.2, 1.0, 0.6),
            ]
            import math
            for i, (r, g, b) in enumerate(colors):
                x = self.x + self.width * (0.2 + 0.6 * abs(math.sin(self._t * 0.4 + i)))
                y = self.y + self.height * (0.15 + 0.7 * abs(math.cos(self._t * 0.35 + i * 0.9)))
                rad = dp(50 + (i % 3) * 30)
                Color(r, g, b, 0.12)
                Ellipse(pos=(x - rad, y - rad), size=(rad * 2, rad * 2))


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = FloatLayout()
        self.bg = NeonBG()
        root.add_widget(self.bg)

        panel = GlassPanel(size_hint=(0.9, 0.55), pos_hint={"center_x": 0.5, "center_y": 0.5})
        panel.add_widget(Label(text="INFINITY RUMBLE", font_size="28sp", bold=True, color=(0.6, 1, 1, 1)))
        for text, screen in [("Spielen", "play"), ("Freunde", "friends"), ("Einstellungen", "settings")]:
            btn = Button(text=text, size_hint_y=None, height=dp(48), background_color=(0.2, 0.5, 0.8, 0.55))
            btn.bind(on_release=lambda *_ , s=screen: setattr(self.manager, "current", s))
            panel.add_widget(btn)
        root.add_widget(panel)
        self.panel = panel
        self.add_widget(root)

    def on_pre_enter(self, *args):
        s = App.get_running_app().settings
        self.panel.alpha = float(s.get("glass_alpha", 0.35))


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        layout.add_widget(Label(text="Einstellungen", font_size="22sp", size_hint_y=None, height=dp(40)))

        self.alpha_label = Label(text="Glass Transparenz", size_hint_y=None, height=dp(24))
        layout.add_widget(self.alpha_label)
        self.alpha_slider = Slider(min=0.15, max=0.85, value=0.35, size_hint_y=None, height=dp(32))
        layout.add_widget(self.alpha_slider)

        self.blur_label = Label(text="Glass Blur-Stärke (simuliert)", size_hint_y=None, height=dp(24))
        layout.add_widget(self.blur_label)
        self.blur_slider = Slider(min=0.0, max=1.0, value=0.6, size_hint_y=None, height=dp(32))
        layout.add_widget(self.blur_slider)

        row = BoxLayout(size_hint_y=None, height=dp(40))
        row.add_widget(Label(text="Auto-Shoot"))
        self.auto_shoot = Switch(active=False)
        row.add_widget(self.auto_shoot)
        layout.add_widget(row)

        row2 = BoxLayout(size_hint_y=None, height=dp(40))
        row2.add_widget(Label(text="Auto-Focus"))
        self.auto_focus = Switch(active=True)
        row2.add_widget(self.auto_focus)
        layout.add_widget(row2)

        save_btn = Button(text="Speichern & zurück", size_hint_y=None, height=dp(48))
        save_btn.bind(on_release=self._save)
        layout.add_widget(save_btn)
        self.add_widget(layout)

    def on_pre_enter(self, *args):
        s = App.get_running_app().settings
        self.alpha_slider.value = float(s.get("glass_alpha", 0.35))
        self.blur_slider.value = float(s.get("glass_blur", 0.6))
        self.auto_shoot.active = bool(s.get("auto_shoot", False))
        self.auto_focus.active = bool(s.get("auto_focus", True))

    def _save(self, *_):
        app = App.get_running_app()
        app.settings["glass_alpha"] = float(self.alpha_slider.value)
        app.settings["glass_blur"] = float(self.blur_slider.value)
        app.settings["auto_shoot"] = bool(self.auto_shoot.active)
        app.settings["auto_focus"] = bool(self.auto_focus.active)
        save_settings(app.settings)
        self.manager.current = "home"


class FriendsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(Label(text="Freunde", font_size="22sp", size_hint_y=None, height=dp(40)))
        box.add_widget(Label(text="Account / QR / Rangliste – Platzhalter. Mit Swift-Repo feature-parität geplant."))
        back = Button(text="Zurück", size_hint_y=None, height=dp(48))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        box.add_widget(back)
        self.add_widget(box)


class PlayScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(Label(text="Spiel-Setup", font_size="22sp", size_hint_y=None, height=dp(40)))
        box.add_widget(Label(text="Modi: Boxkampf · Block · Farbkampf\nTeams 2–10 · Lobby Freunde/Online"))
        back = Button(text="Zurück", size_hint_y=None, height=dp(48))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        box.add_widget(back)
        self.add_widget(box)


class InfinityRumbleApp(App):
    settings = ObjectProperty({})

    def build(self):
        self.settings = load_settings()
        Window.clearcolor = (0, 0, 0, 1)
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(SettingsScreen(name="settings"))
        sm.add_widget(FriendsScreen(name="friends"))
        sm.add_widget(PlayScreen(name="play"))
        return sm


if __name__ == "__main__":
    InfinityRumbleApp().run()
