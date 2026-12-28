[app]
title = Control Vehicular
package.name = controlvehicular
package.domain = org.vehiculo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0

requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0,plyer

orientation = landscape
fullscreen = 1

android.permissions = INTERNET,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION
android.api = 33
android.minapi = 21
android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/25.2.9519653
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True
p4a.branch = release-2024.01.21

[buildozer]
log_level = 1
warn_on_root = 0
