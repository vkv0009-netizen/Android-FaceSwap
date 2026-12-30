[app]
title = Offline FaceSwap AI
package.name = faceswapai
package.domain = org.faceswapai
source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,onnx,txt
version = 1.0.0

# Keep the first CI build focused on validating the Kivy/KivyMD Android app.
# InsightFace and ONNX Runtime require custom Android integration and are
# intentionally not listed as pip requirements here.
requirements = python3,kivy,kivymd==1.2.0

orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO

[buildozer]
log_level = 2
warn_on_root = 1
