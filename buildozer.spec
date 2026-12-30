title = Offline FaceSwap AI
package.name = faceswapai
package.domain = org.yourname
source.dir = .
source.include_exts = py,png,jpg,kv
version = 1.0
requirements = python3,kivy,kivymd,opencv-python-headless,numpy,insightface,onnxruntime

# Critical permissions for Android 11+
android.permissions = READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE
android.api = 31
