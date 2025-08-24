[app]
title = Central Jati Cell
package.name = Central Jati
package.domain = com.central.cell
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy==2.1.0,kivymd==1.1.1,pyzbar,pillow,openssl,sqlite3
orientation = portrait
osx.python_version = 3
osx.kivy_version = 2.1.0
fullscreen = 0
android.permissions = CAMERA,INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 35
android.minapi = 21
android.ndk = 23b
p4a.branch = master
android.gradle_dependencies = 'com.journeyapps:zxing-android-embedded:4.3.0'
android.add_src = 
android.arch = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
