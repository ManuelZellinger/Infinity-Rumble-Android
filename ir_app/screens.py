from __future__ import annotations

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.slider import Slider
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner

from .settings_store import save
from .widgets import GlassPanel, NeonBG, BallWidget


def _app():
    return App.get_running_app()


def _t(de: str, en: str) -> str:
    return de if _app().settings.get("language", "de") == "de" else en


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = FloatLayout()
        self.bg = NeonBG()
        root.add_widget(self.bg)
        self.panel = GlassPanel(size_hint=(0.9, 0.58), pos_hint={"center_x": 0.5, "center_y": 0.5})
        self.panel.add_widget(Label(text="INFINITY RUMBLE", font_size="26sp", bold=True, color=(0.6, 1, 1, 1), size_hint_y=None, height=dp(40)))
        for text_key, screen in [(("Spielen", "Play"), "play"), (("Freunde", "Friends"), "friends"), (("Einstellungen", "Settings"), "settings")]:
            btn = Button(text=text_key[0], size_hint_y=None, height=dp(48), background_color=(0.15, 0.45, 0.75, 0.55))
            btn.bind(on_release=lambda *_ , s=screen: setattr(self.manager, "current", s))
            self.panel.add_widget(btn)
            setattr(self, f"_btn_{screen}", btn)
        root.add_widget(self.panel)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        s = _app().settings
        self.panel.alpha = float(s.get("glass_alpha", 0.38))
        self.bg.set_animated(bool(s.get("particles", True)))
        self._btn_play.text = _t("Spielen", "Play")
        self._btn_friends.text = _t("Freunde", "Friends")
        self._btn_settings.text = _t("Einstellungen", "Settings")


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        layout.add_widget(Label(text="Settings", font_size="22sp", size_hint_y=None, height=dp(36)))

        self.alpha_slider = Slider(min=0.15, max=0.85, value=0.38, size_hint_y=None, height=dp(28))
        self.blur_slider = Slider(min=0.0, max=1.0, value=0.55, size_hint_y=None, height=dp(28))
        layout.add_widget(Label(text="Glass Transparenz", size_hint_y=None, height=dp(22)))
        layout.add_widget(self.alpha_slider)
        layout.add_widget(Label(text="Glass Blur (simuliert)", size_hint_y=None, height=dp(22)))
        layout.add_widget(self.blur_slider)

        self.auto_shoot = Switch(active=False)
        self.auto_focus = Switch(active=True)
        self.particles = Switch(active=True)
        self.tracers = Switch(active=True)
        for title, sw in [("Auto-Shoot", self.auto_shoot), ("Auto-Focus", self.auto_focus), ("Partikel", self.particles), ("Tracer", self.tracers)]:
            row = BoxLayout(size_hint_y=None, height=dp(36))
            row.add_widget(Label(text=title))
            row.add_widget(sw)
            layout.add_widget(row)

        self.lang = Spinner(text="de", values=("de", "en"), size_hint_y=None, height=dp(40))
        layout.add_widget(Label(text="Sprache / Language", size_hint_y=None, height=dp(22)))
        layout.add_widget(self.lang)

        save_btn = Button(text="Speichern", size_hint_y=None, height=dp(48), background_color=(0.1, 0.7, 0.5, 0.8))
        save_btn.bind(on_release=self._save)
        layout.add_widget(save_btn)
        back = Button(text="Zurück", size_hint_y=None, height=dp(44))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        layout.add_widget(back)
        self.add_widget(layout)

    def on_pre_enter(self, *args):
        s = _app().settings
        self.alpha_slider.value = float(s.get("glass_alpha", 0.38))
        self.blur_slider.value = float(s.get("glass_blur", 0.55))
        self.auto_shoot.active = bool(s.get("auto_shoot", False))
        self.auto_focus.active = bool(s.get("auto_focus", True))
        self.particles.active = bool(s.get("particles", True))
        self.tracers.active = bool(s.get("tracers", True))
        self.lang.text = s.get("language", "de")

    def _save(self, *_):
        app = _app()
        app.settings["glass_alpha"] = float(self.alpha_slider.value)
        app.settings["glass_blur"] = float(self.blur_slider.value)
        app.settings["auto_shoot"] = bool(self.auto_shoot.active)
        app.settings["auto_focus"] = bool(self.auto_focus.active)
        app.settings["particles"] = bool(self.particles.active)
        app.settings["tracers"] = bool(self.tracers.active)
        app.settings["language"] = self.lang.text
        save(app.settings)
        self.manager.current = "home"


class FriendsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.root_box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        self.title = Label(text="Freunde", font_size="22sp", size_hint_y=None, height=dp(36))
        self.root_box.add_widget(self.title)
        self.ball = BallWidget(size_hint_y=None, height=dp(80))
        self.root_box.add_widget(self.ball)
        self.info = Label(text="", size_hint_y=None, height=dp(28))
        self.root_box.add_widget(self.info)

        form = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.first = TextInput(hint_text="Vorname", multiline=False)
        self.last = TextInput(hint_text="Nachname", multiline=False)
        save_acc = Button(text="Account", size_hint_x=0.35)
        save_acc.bind(on_release=self._save_account)
        form.add_widget(self.first)
        form.add_widget(self.last)
        form.add_widget(save_acc)
        self.root_box.add_widget(form)

        add_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.friend_in = TextInput(hint_text="Freund Name", multiline=False)
        add_btn = Button(text="+", size_hint_x=0.2)
        add_btn.bind(on_release=self._add_friend)
        add_row.add_widget(self.friend_in)
        add_row.add_widget(add_btn)
        self.root_box.add_widget(add_row)

        self.friends_box = BoxLayout(orientation="vertical", size_hint_y=None)
        self.friends_box.bind(minimum_height=self.friends_box.setter("height"))
        self.root_box.add_widget(self.friends_box)

        face_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        face_row.add_widget(Label(text="Face"))
        self.face_slider = Slider(min=0, max=7, value=0, step=1)
        self.face_slider.bind(value=self._on_face)
        face_row.add_widget(self.face_slider)
        self.root_box.add_widget(face_row)

        pat_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        pat_row.add_widget(Label(text="Pattern"))
        self.pat_slider = Slider(min=0, max=7, value=0, step=1)
        self.pat_slider.bind(value=self._on_pat)
        pat_row.add_widget(self.pat_slider)
        self.root_box.add_widget(pat_row)

        back = Button(text="Zurück", size_hint_y=None, height=dp(44))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        self.root_box.add_widget(back)
        self.add_widget(self.root_box)

    def on_pre_enter(self, *args):
        s = _app().settings
        name = f"{s.get('first_name', '')} {s.get('last_name', '')}".strip()
        self.info.text = name or _t("Kein Account", "No account")
        self.ball.face = int(s.get("face_id", 0))
        self.ball.pattern = int(s.get("pattern_id", 0))
        self.face_slider.value = int(s.get("face_id", 0))
        self.pat_slider.value = int(s.get("pattern_id", 0))
        self._reload_friends()

    def _save_account(self, *_):
        s = _app().settings
        s["first_name"] = self.first.text.strip()
        s["last_name"] = self.last.text.strip()
        save(s)
        self.info.text = f"{s['first_name']} {s['last_name']}".strip()

    def _add_friend(self, *_):
        name = self.friend_in.text.strip()
        if not name:
            return
        friends = list(_app().settings.get("friends") or [])
        if name not in friends:
            friends.append(name)
            _app().settings["friends"] = friends
            save(_app().settings)
        self.friend_in.text = ""
        self._reload_friends()

    def _reload_friends(self):
        self.friends_box.clear_widgets()
        for name in _app().settings.get("friends") or []:
            row = BoxLayout(size_hint_y=None, height=dp(36))
            row.add_widget(Label(text=name))
            rm = Button(text="−", size_hint_x=0.2, background_color=(0.8, 0.2, 0.2, 0.8))
            rm.bind(on_release=lambda *_ , n=name: self._remove(n))
            row.add_widget(rm)
            self.friends_box.add_widget(row)

    def _remove(self, name: str):
        friends = [f for f in (_app().settings.get("friends") or []) if f != name]
        _app().settings["friends"] = friends
        save(_app().settings)
        self._reload_friends()

    def _on_face(self, _, v):
        _app().settings["face_id"] = int(v)
        self.ball.face = int(v)
        save(_app().settings)

    def _on_pat(self, _, v):
        _app().settings["pattern_id"] = int(v)
        self.ball.pattern = int(v)
        save(_app().settings)


class PlayScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        box.add_widget(Label(text="Play Setup", font_size="22sp", size_hint_y=None, height=dp(36)))
        self.mode = Spinner(text="box", values=("box", "block", "colorFight"), size_hint_y=None, height=dp(44))
        self.lobby = Spinner(text="onlineOnly", values=("friendsOnly", "friendsOnline", "onlineOnly", "privateLobby"), size_hint_y=None, height=dp(44))
        self.teams = Slider(min=2, max=10, value=2, step=1, size_hint_y=None, height=dp(28))
        self.per_team = Slider(min=1, max=10, value=3, step=1, size_hint_y=None, height=dp(28))
        self.team_label = Label(text="Teams: 2", size_hint_y=None, height=dp(22))
        self.per_label = Label(text="Pro Team: 3", size_hint_y=None, height=dp(22))
        self.teams.bind(value=lambda *_: setattr(self.team_label, "text", f"Teams: {int(self.teams.value)}"))
        self.per_team.bind(value=lambda *_: setattr(self.per_label, "text", f"Pro Team: {int(self.per_team.value)}"))
        for w in (self.mode, self.lobby, self.team_label, self.teams, self.per_label, self.per_team):
            box.add_widget(w)
        start = Button(text="Start", size_hint_y=None, height=dp(48), background_color=(0.1, 0.75, 0.85, 0.9))
        start.bind(on_release=self._start)
        box.add_widget(start)
        back = Button(text="Zurück", size_hint_y=None, height=dp(44))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        box.add_widget(back)
        self.add_widget(box)

    def on_pre_enter(self, *args):
        s = _app().settings
        self.mode.text = s.get("last_mode", "box")
        self.teams.value = int(s.get("team_count", 2))
        self.per_team.value = int(s.get("per_team", 3))

    def _start(self, *_):
        s = _app().settings
        s["last_mode"] = self.mode.text
        s["team_count"] = int(self.teams.value)
        s["per_team"] = int(self.per_team.value)
        save(s)
        self.manager.current = "game"


class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        from .game_arena import ArenaWidget
        root = FloatLayout()
        self.arena = ArenaWidget(size_hint=(1, 1))
        root.add_widget(self.arena)
        bar = BoxLayout(size_hint=(1, None), height=dp(52), pos_hint={"top": 1}, padding=dp(8))
        leave = Button(text="X", size_hint_x=None, width=dp(48))
        leave.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        bar.add_widget(leave)
        bar.add_widget(Label(text="Arena"))
        root.add_widget(bar)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        s = _app().settings
        self.arena.configure(
            auto_shoot=bool(s.get("auto_shoot", False)),
            tracers=bool(s.get("tracers", True)),
            face=int(s.get("face_id", 0)),
            pattern=int(s.get("pattern_id", 0)),
        )
