
[app]

title = Kasir Yopa Agustina
package.name = kasiryopa
package.domain = com.yopa
source.dir = .
source.include_exts = py,json,png,jpg,kv
version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions =
android.api = 34
android.minapi = 23
android.archs = arm64-v8a
android.ndk = 25b
android.accept_sdk_license = True
android.sdk_path = /home/runner/.buildozer/android/platform/android-sdk

[buildozer]

log_level = 2
warn_on_root = 1
