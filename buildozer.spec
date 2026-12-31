
[app]

title = Offline FaceSwap AI
package.name = faceswapai
package.domain = org.faceswapai

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,onnx,txt

version = 1.0.0

requirements = python3,kivy,kivymd==1.2.0

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 24
android.archs = arm64-v8a

android.ndk = 27b
android.ndk_api = 24
android.build_tools_version = 35.0.0

android.accept_sdk_license = True
android.skip_update = True

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO,INTERNET

p4a.bootstrap = sdl2
p4a.branch = master

[buildozer]

log_level = 2
warn_on_root = 1
