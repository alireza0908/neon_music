import os
import random
import json

from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import platform
from kivy.metrics import dp


KV = """
<NeonButton@Button>:
    background_normal: ''
    background_down: ''
    background_color: (0.32, 0.07, 0.72, 1)
    color: (1, 1, 1, 1)
    font_size: '19sp'
    bold: True
    size_hint_y: None
    height: '52dp'

<MainScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: '12dp'
        spacing: '9dp'

        canvas.before:
            Color:
                rgba: (0.025, 0.018, 0.07, 1)
            Rectangle:
                pos: self.pos
                size: self.size

        Label:
            text: '[b][color=ae69ff]NEON[/color] [color=38dfff]MUSIC[/color][/b]'
            markup: True
            font_size: '34sp'
            size_hint_y: None
            height: '62dp'

        BoxLayout:
            orientation: 'vertical'
            padding: '12dp'
            spacing: '7dp'
            size_hint_y: None
            height: '150dp'

            canvas.before:
                Color:
                    rgba: (0.10, 0.065, 0.19, 1)
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [18]

            Label:
                id: now_playing
                text: 'آهنگی انتخاب نشده'
                color: (1, 1, 1, 1)
                font_size: '21sp'
                bold: True

            Label:
                id: playback_status
                text: 'آماده پخش'
                color: (0.35, 0.85, 1, 1)
                font_size: '16sp'

            Slider:
                id: volume
                min: 0
                max: 1
                value: 0.8
                on_value: app.set_volume(self.value)

        BoxLayout:
            size_hint_y: None
            height: '52dp'
            spacing: '7dp'

            NeonButton:
                text: 'قبلی'
                on_release: app.previous_track()

            NeonButton:
                text: '▶ / ❚❚'
                on_release: app.toggle_play()

            NeonButton:
                text: 'بعدی'
                on_release: app.next_track()

        BoxLayout:
            size_hint_y: None
            height: '48dp'
            spacing: '7dp'

            NeonButton:
                id: shuffle_btn
                text: 'تصادفی: خاموش'
                font_size: '15sp'
                on_release: app.toggle_shuffle()

            NeonButton:
                id: repeat_btn
                text: 'تکرار: خاموش'
                font_size: '15sp'
                on_release: app.toggle_repeat()

            NeonButton:
                text: '★ علاقه‌مندی'
                font_size: '15sp'
                on_release: app.show_favorites()

        BoxLayout:
            size_hint_y: None
            height: '48dp'
            spacing: '7dp'

            TextInput:
                id: search
                hint_text: 'جستجوی آهنگ...'
                multiline: False
                font_size: '17sp'
                background_color: (0.10, 0.08, 0.18, 1)
                foreground_color: (1, 1, 1, 1)
                hint_text_color: (0.65, 0.62, 0.75, 1)
                on_text: app.filter_tracks(self.text)

            NeonButton:
                text: 'اسکن آهنگ‌ها'
                size_hint_x: 0.85
                font_size: '16sp'
                on_release: app.scan_music()

        BoxLayout:
            orientation: 'vertical'
            padding: '10dp'
            spacing: '7dp'

            canvas.before:
                Color:
                    rgba: (0.075, 0.055, 0.14, 1)
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [18]

            Label:
                text: '[b][color=42dcff]لیست پخش[/color][/b]'
                markup: True
                font_size: '21sp'
                size_hint_y: None
                height: '34dp'

            ScrollView:
                do_scroll_x: False

                GridLayout:
                    id: playlist
                    cols: 1
                    spacing: '6dp'
                    size_hint_y: None
                    height: self.minimum_height

        Label:
            id: status
            text: 'برای شروع اسکن آهنگ‌ها را بزن.'
            color: (0.72, 0.70, 0.84, 1)
            font_size: '14sp'
            size_hint_y: None
            height: '28dp'
"""


class MainScreen(Screen):
    pass


class NeonMusicApp(App):

    def build(self):
        self.title = "NEON MUSIC"

        Window.clearcolor = (0.025, 0.018, 0.07, 1)

        self.tracks = []
        self.filtered = []
        self.index = -1
        self.sound = None

        self.shuffle = False
        self.repeat = False
        self.favorites_only = False
        self.favorites = set()
        self.volume = 0.8

        self.request_permissions()

        Builder.load_string(KV)

        self.sm = ScreenManager()
        self.sm.add_widget(MainScreen(name="main"))

        return self.sm

    def request_permissions(self):
        if platform == "android":
            try:
                from android.permissions import (
                    request_permissions, Permission
                )

                permissions = [
                    Permission.READ_EXTERNAL_STORAGE
                ]

                if hasattr(Permission, "READ_MEDIA_AUDIO"):
                    permissions.append(Permission.READ_MEDIA_AUDIO)

                request_permissions(permissions)

            except Exception:
                pass

    def on_start(self):
        self.load_favorites()

    def favorites_file(self):
        return os.path.join(
            self.user_data_dir, "favorites.json"
        )

    def load_favorites(self):
        try:
            with open(self.favorites_file(), "r",
                      encoding="utf-8") as f:
                self.favorites = set(json.load(f))
        except Exception:
            self.favorites = set()

    def save_favorites(self):
        try:
            with open(self.favorites_file(), "w",
                      encoding="utf-8") as f:
                json.dump(
                    list(self.favorites), f,
                    ensure_ascii=False
                )
        except Exception:
            pass

    def scan_music(self):

        roots = [
            "/storage/emulated/0/Music",
            "/storage/emulated/0/Download",
            "/storage/emulated/0"
        ]

        found = []

        extensions = (
            ".mp3", ".ogg", ".wav", ".m4a", ".flac"
        )

        for root in roots:

            if not os.path.isdir(root):
                continue

            for current, dirs, files in os.walk(root):

                dirs[:] = [
                    d for d in dirs
                    if d not in (
                        ".thumbnails", "Android",
                        "obb", "data"
                    )
                ]

                for name in files:

                    if name.lower().endswith(extensions):

                        path = os.path.join(current, name)

                        if path not in found:
                            found.append(path)

                if len(found) >= 700:
                    break

            if len(found) >= 700:
                break

        self.tracks = sorted(
            found,
            key=lambda p: os.path.basename(p).lower()
        )

        self.favorites_only = False
        self.filtered = list(self.tracks)

        self.render_playlist()

        if found:
            self.set_status(
                f"{len(found)} آهنگ پیدا شد."
            )
        else:
            self.set_status(
                "آهنگی پیدا نشد؛ مجوز دسترسی را بررسی کن."
            )

    def render_playlist(self):

        box = self.sm.get_screen("main").ids.playlist
        box.clear_widgets()

        for path in self.filtered:

            name = os.path.basename(path)
            is_fav = path in self.favorites

            row = BoxLayout(
                size_hint_y=None,
                height=dp(49),
                spacing=dp(5)
            )

            play = Button(
                text=("★  " if is_fav else "") + name,
                size_hint_x=0.82,
                font_size="16sp",
                background_normal="",
                background_color=(0.12, 0.085, 0.23, 1),
                color=(0.95, 0.93, 1, 1),
                halign="left"
            )

            play.bind(
                on_release=lambda instance, p=path:
                self.play_path(p)
            )

            fav = Button(
                text="★" if is_fav else "☆",
                size_hint_x=0.18,
                font_size="22sp",
                background_normal="",
                background_color=(0.25, 0.08, 0.42, 1),
                color=(0.45, 0.85, 1, 1)
            )

            fav.bind(
                on_release=lambda instance, p=path:
                self.toggle_favorite(p)
            )

            row.add_widget(play)
            row.add_widget(fav)

            box.add_widget(row)

    def filter_tracks(self, value):

        value = (value or "").lower()

        source = [
            p for p in self.tracks
            if not self.favorites_only
            or p in self.favorites
        ]

        self.filtered = [
            p for p in source
            if value in os.path.basename(p).lower()
        ]

        self.render_playlist()

    def play_path(self, path):

        try:

            if self.sound:
                self.sound.stop()

            self.sound = SoundLoader.load(path)

            if not self.sound:
                self.set_status(
                    "این فایل با موتور صوتی قابل پخش نیست."
                )
                return

            self.sound.volume = self.volume
            self.sound.play()

            self.index = self.tracks.index(path)

            self.sm.get_screen(
                "main"
            ).ids.now_playing.text = os.path.basename(path)

            self.sm.get_screen(
                "main"
            ).ids.playback_status.text = "در حال پخش"

            self.set_status("پخش شروع شد")

        except Exception as e:

            self.set_status(
                "خطای پخش: " + str(e)[:65]
            )

    def toggle_play(self):

        if not self.sound:

            if self.filtered:
                self.play_path(self.filtered[0])
            else:
                self.scan_music()

            return

        if self.sound.state == "play":

            self.sound.stop()

            self.sm.get_screen(
                "main"
            ).ids.playback_status.text = "متوقف"

            self.set_status("پخش متوقف شد")

        else:

            self.sound.play()

            self.sm.get_screen(
                "main"
            ).ids.playback_status.text = "در حال پخش"

            self.set_status("در حال پخش")

    def next_track(self):

        if not self.tracks:
            self.scan_music()
            return

        if self.shuffle and len(self.tracks) > 1:

            choices = [
                i for i in range(len(self.tracks))
                if i != self.index
            ]

            self.index = random.choice(choices)

        else:

            self.index = (
                self.index + 1
            ) % len(self.tracks)

        self.play_path(self.tracks[self.index])

    def previous_track(self):

        if not self.tracks:
            self.scan_music()
            return

        self.index = (
            self.index - 1
        ) % len(self.tracks)

        self.play_path(self.tracks[self.index])

    def toggle_shuffle(self):

        self.shuffle = not self.shuffle

        self.sm.get_screen(
            "main"
        ).ids.shuffle_btn.text = (
            "تصادفی: روشن"
            if self.shuffle
            else "تصادفی: خاموش"
        )

    def toggle_repeat(self):

        self.repeat = not self.repeat

        self.sm.get_screen(
            "main"
        ).ids.repeat_btn.text = (
            "تکرار: روشن"
            if self.repeat
            else "تکرار: خاموش"
        )

        self.set_status(
            "تکرار روشن شد"
            if self.repeat
            else "تکرار خاموش شد"
        )

    def toggle_favorite(self, path):

        if path in self.favorites:
            self.favorites.remove(path)
        else:
            self.favorites.add(path)

        self.save_favorites()
        self.render_playlist()

    def show_favorites(self):

        self.favorites_only = not self.favorites_only

        query = self.sm.get_screen(
            "main"
        ).ids.search.text

        self.filter_tracks(query)

        self.set_status(
            "نمایش علاقه‌مندی‌ها"
            if self.favorites_only
            else "نمایش همه آهنگ‌ها"
        )

    def set_volume(self, value):

        self.volume = float(value)

        if self.sound:
            self.sound.volume = self.volume

    def set_status(self, text):

        self.sm.get_screen(
            "main"
        ).ids.status.text = text


if __name__ == "__main__":
    NeonMusicApp().run()
