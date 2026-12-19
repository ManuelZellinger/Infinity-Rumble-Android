"""Infinity Rumble – Android (Python/Kivy). Feature-parity client with the Swift app."""
from __future__ import annotations

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, FadeTransition

from ir_app.settings_store import load
from ir_app.screens import HomeScreen, SettingsScreen, FriendsScreen, PlayScreen, GameScreen


class InfinityRumbleApp(App):
    def build(self):
        self.settings = load()
        Window.clearcolor = (0, 0, 0, 1)
        sm = ScreenManager(transition=FadeTransition(duration=0.15))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(SettingsScreen(name="settings"))
        sm.add_widget(FriendsScreen(name="friends"))
        sm.add_widget(PlayScreen(name="play"))
        sm.add_widget(GameScreen(name="game"))
        return sm


if __name__ == "__main__":
    InfinityRumbleApp().run()
