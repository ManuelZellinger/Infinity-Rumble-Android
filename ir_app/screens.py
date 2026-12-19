from __future__ import annotations

from pathlib import Path
from tempfile import gettempdir

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput

from .settings_store import save
from .widgets import NeonBG, BallWidget
from .liquid_glass import LiquidGlassPanel, LiquidGlassButton
from .qrutil import friend_payload, make_qr_png_path, parse_friend_payload


def _app():
    return App.get_running_app()


def _t(de: str, en: str) -> str:
    return de if _app().settings.get("language", "de") == "de" else en


def _glass_kwargs():
    s = _app().settings
    return dict(
        glass_alpha=float(s.get("glass_alpha", 0.38)),
        blur_strength=float(s.get("glass_blur", 0.55)),
        interactive=bool(s.get("glass_interactive", True)),
        use_tint=bool(s.get("glass_tint", False)),
        tint_rgb=[0.2, 0.75, 0.95],
    )


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = FloatLayout()
        self.bg = NeonBG()
        root.add_widget(self.bg)

        self.panel = LiquidGlassPanel(
            size_hint=(0.9, 0.62),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
        )
        self.panel.add_widget(Label(
            text="INFINITY RUMBLE", font_size="26sp", bold=True,
            color=(0.7, 1, 1, 1), size_hint_y=None, height=dp(40),
        ))
        self.panel.add_widget(Label(
            text="Android · Liquid Glass Clone", font_size="12sp",
            color=(0.75, 0.8, 0.9, 1), size_hint_y=None, height=dp(22),
        ))

        self._btn_play = LiquidGlassButton(text="Spielen", size_hint_y=None, height=dp(52))
        self._btn_friends = LiquidGlassButton(text="Freunde", size_hint_y=None, height=dp(52))
        self._btn_settings = LiquidGlassButton(text="Einstellungen", size_hint_y=None, height=dp(52))
        self._btn_play.bind(on_release=lambda *_: setattr(self.manager, "current", "play"))
        self._btn_friends.bind(on_release=lambda *_: setattr(self.manager, "current", "friends"))
        self._btn_settings.bind(on_release=lambda *_: setattr(self.manager, "current", "settings"))
        for b in (self._btn_play, self._btn_friends, self._btn_settings):
            self.panel.add_widget(b)

        root.add_widget(self.panel)
        self.add_widget(root)

    def on_pre_enter(self, *args):
        s = _app().settings
        kw = _glass_kwargs()
        for key, val in kw.items():
            setattr(self.panel, key, val)
        for b in (self._btn_play, self._btn_friends, self._btn_settings):
            b.glass_alpha = kw["glass_alpha"]
            b.blur_strength = kw["blur_strength"]
            b.use_tint = kw["use_tint"]
        self.bg.set_animated(bool(s.get("particles", True)))
        self._btn_play.set_text(_t("Spielen", "Play"))
        self._btn_friends.set_text(_t("Freunde", "Friends"))
        self._btn_settings.set_text(_t("Einstellungen", "Settings"))


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        layout.add_widget(Label(text="Settings", font_size="22sp", size_hint_y=None, height=dp(36)))
        layout.add_widget(Label(
            text="Liquid-Glass-Klon: Transparenz & Blur einstellbar (bei Apple nicht möglich).",
            font_size="11sp", size_hint_y=None, height=dp(40),
        ))

        self.preview = LiquidGlassPanel(size_hint_y=None, height=dp(72))
        self.preview.add_widget(Label(text="Glass Preview", color=(1, 1, 1, 0.9)))
        layout.add_widget(self.preview)

        self.alpha_slider = Slider(min=0.15, max=0.85, value=0.38, size_hint_y=None, height=dp(28))
        self.blur_slider = Slider(min=0.0, max=1.0, value=0.55, size_hint_y=None, height=dp(28))
        self.alpha_slider.bind(value=self._live)
        self.blur_slider.bind(value=self._live)
        layout.add_widget(Label(text="Transparenz (alpha)", size_hint_y=None, height=dp(20)))
        layout.add_widget(self.alpha_slider)
        layout.add_widget(Label(text="Blur / Glow-Stärke", size_hint_y=None, height=dp(20)))
        layout.add_widget(self.blur_slider)

        self.glass_interactive = Switch(active=True)
        self.glass_tint = Switch(active=False)
        self.auto_shoot = Switch(active=False)
        self.auto_focus = Switch(active=True)
        self.particles = Switch(active=True)
        self.tracers = Switch(active=True)
        for title, sw in [
            ("Glass interaktiv", self.glass_interactive),
            ("Glass Tint", self.glass_tint),
            ("Auto-Shoot", self.auto_shoot),
            ("Auto-Focus", self.auto_focus),
            ("Partikel", self.particles),
            ("Tracer", self.tracers),
        ]:
            row = BoxLayout(size_hint_y=None, height=dp(34))
            row.add_widget(Label(text=title))
            row.add_widget(sw)
            layout.add_widget(row)

        self.lang = Spinner(text="de", values=("de", "en"), size_hint_y=None, height=dp(40))
        layout.add_widget(self.lang)

        save_btn = Button(text="Speichern", size_hint_y=None, height=dp(48), background_color=(0.1, 0.7, 0.5, 0.8))
        save_btn.bind(on_release=self._save)
        layout.add_widget(save_btn)
        back = Button(text="Zurück", size_hint_y=None, height=dp(44))
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        layout.add_widget(back)
        self.add_widget(layout)

    def _live(self, *_):
        self.preview.glass_alpha = float(self.alpha_slider.value)
        self.preview.blur_strength = float(self.blur_slider.value)
        self.preview.use_tint = bool(self.glass_tint.active)
        self.preview.interactive = bool(self.glass_interactive.active)

    def on_pre_enter(self, *args):
        s = _app().settings
        self.alpha_slider.value = float(s.get("glass_alpha", 0.38))
        self.blur_slider.value = float(s.get("glass_blur", 0.55))
        self.glass_interactive.active = bool(s.get("glass_interactive", True))
        self.glass_tint.active = bool(s.get("glass_tint", False))
        self.auto_shoot.active = bool(s.get("auto_shoot", False))
        self.auto_focus.active = bool(s.get("auto_focus", True))
        self.particles.active = bool(s.get("particles", True))
        self.tracers.active = bool(s.get("tracers", True))
        self.lang.text = s.get("language", "de")
        self._live()

    def _save(self, *_):
        app = _app()
        app.settings["glass_alpha"] = float(self.alpha_slider.value)
        app.settings["glass_blur"] = float(self.blur_slider.value)
        app.settings["glass_interactive"] = bool(self.glass_interactive.active)
        app.settings["glass_tint"] = bool(self.glass_tint.active)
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
        self.root_box.add_widget(Label(text="Freunde", font_size="22sp", size_hint_y=None, height=dp(36)))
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

        qr_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        qr_btn = Button(text="QR zeigen")
        qr_btn.bind(on_release=self._show_qr)
        scan_btn = Button(text="QR / Name")
        scan_btn.bind(on_release=self._manual_scan)
        qr_row.add_widget(qr_btn)
        qr_row.add_widget(scan_btn)
        self.root_box.add_widget(qr_row)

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

        for label, attr in [("Face", "face_slider"), ("Pattern", "pat_slider")]:
            row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
            row.add_widget(Label(text=label))
            sl = Slider(min=0, max=7, value=0, step=1)
            setattr(self, attr, sl)
            row.add_widget(sl)
            self.root_box.add_widget(row)
        self.face_slider.bind(value=self._on_face)
        self.pat_slider.bind(value=self._on_pat)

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

    def _show_qr(self, *_):
        s = _app().settings
        payload = friend_payload(s.get("first_name", ""), s.get("last_name", ""))
        if not payload or payload.endswith("name="):
            Popup(title="Account fehlt", content=Label(text="Zuerst Vor- und Nachname speichern."), size_hint=(0.8, 0.3)).open()
            return
        path = Path(gettempdir()) / "ir_friend_qr.png"
        out = make_qr_png_path(payload, path)
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        if out:
            box.add_widget(Image(source=str(out), allow_stretch=True, keep_ratio=True))
        box.add_widget(Label(text=payload, font_size="10sp"))
        Popup(title="Freund-QR", content=box, size_hint=(0.9, 0.7)).open()

    def _manual_scan(self, *_):
        tin = TextInput(hint_text="QR-Text oder Name", multiline=False)
        def apply(_):
            name = parse_friend_payload(tin.text)
            if name:
                self._add_named(name)
            popup.dismiss()
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        box.add_widget(tin)
        ok = Button(text="Hinzufügen", size_hint_y=None, height=dp(40))
        ok.bind(on_release=apply)
        box.add_widget(ok)
        popup = Popup(title="QR / Name", content=box, size_hint=(0.9, 0.35))
        popup.open()

    def _add_friend(self, *_):
        self._add_named(self.friend_in.text.strip())
        self.friend_in.text = ""

    def _add_named(self, name: str):
        if not name:
            return
        friends = list(_app().settings.get("friends") or [])
        if name not in friends:
            friends.append(name)
            _app().settings["friends"] = friends
            save(_app().settings)
        self._reload_friends()

    def _reload_friends(self):
        self.friends_box.clear_widgets()
        selected = set(_app().settings.get("selected_friends") or [])
        for name in _app().settings.get("friends") or []:
            row = BoxLayout(size_hint_y=None, height=dp(36))
            row.add_widget(Label(text=name))
            mark = "−" if name in selected else "+"
            btn = Button(text=mark, size_hint_x=0.2,
                         background_color=(0.8, 0.2, 0.2, 0.8) if name in selected else (0.2, 0.7, 0.3, 0.8))
            btn.bind(on_release=lambda *_ , n=name: self._toggle(n))
            row.add_widget(btn)
            self.friends_box.add_widget(row)

    def _toggle(self, name: str):
        sel = list(_app().settings.get("selected_friends") or [])
        if name in sel:
            sel.remove(name)
        else:
            sel.append(name)
        _app().settings["selected_friends"] = sel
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
        self.lobby.text = s.get("last_lobby", "onlineOnly")
        self.teams.value = int(s.get("team_count", 2))
        self.per_team.value = int(s.get("per_team", 3))

    def _start(self, *_):
        s = _app().settings
        s["last_mode"] = self.mode.text
        s["last_lobby"] = self.lobby.text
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
