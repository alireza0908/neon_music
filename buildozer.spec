[app]

title = NEON MUSIC
package.name = neonmusic
package.domain = com.alireza

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,webp,ttf,json,txt

version = 1.1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,READ_MEDIA_AUDIO
android.api = 33
android.minapi = 21
android.archs = armeabi-v7a

android.accept_sdk_license = True
android.allow_backup = True

p4a.bootstrap = sdl2


[buildozer]

log_level = 2
warn_on_root = 1
