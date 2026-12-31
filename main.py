import os
import shutil
import threading
from pathlib import Path

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.storage.jsonstore import JsonStore
from kivymd.app import MDApp
from kivymd.uix.filemanager import MDFileManager

from Engine import FaceSwapEngine


KV = '''
MDScreen:
    MDBoxLayout:
        orientation: "vertical"
        md_bg_color: app.theme_cls.bg_dark

        MDTopAppBar:
            title: "FACE SWAP AI"
            elevation: 2
            left_action_items: [["robot", lambda x: None]]
            right_action_items: [["information-outline", lambda x: app.show_info()]]

        ScrollView:
            do_scroll_x: False

            MDBoxLayout:
                orientation: "vertical"
                adaptive_height: True
                padding: "18dp"
                spacing: "16dp"

                MDBoxLayout:
                    orientation: "vertical"
                    adaptive_height: True
                    spacing: "5dp"

                    MDLabel:
                        text: "Create something\\\\namazing."
                        font_style: "H4"
                        bold: True
                        adaptive_height: True

                    MDLabel:
                        text: "Offline AI Face Replacement Studio"
                        theme_text_color: "Secondary"
                        adaptive_height: True

                MDCard:
                    orientation: "vertical"
                    padding: "16dp"
                    spacing: "10dp"
                    size_hint_y: None
                    height: "105dp"
                    radius: [18, 18, 18, 18]
                    elevation: 2
                    md_bg_color: app.theme_cls.bg_light

                    MDLabel:
                        text: "YOUR WORKSPACE"
                        font_style: "Caption"
                        theme_text_color: "Secondary"
                        adaptive_height: True

                    MDLabel:
                        text: "Ready to create"
                        font_style: "H6"
                        bold: True
                        adaptive_height: True

                    MDLabel:
                        text: "Select your model and images below."
                        theme_text_color: "Secondary"
                        adaptive_height: True

                MDLabel:
                    text: "01  AI MODEL"
                    font_style: "Subtitle1"
                    bold: True
                    adaptive_height: True

                MDCard:
                    orientation: "horizontal"
                    padding: "12dp"
                    spacing: "10dp"
                    size_hint_y: None
                    height: "90dp"
                    radius: [16, 16, 16, 16]
                    elevation: 1

                    MDIcon:
                        icon: "brain"
                        theme_text_color: "Custom"
                        text_color: app.theme_cls.primary_color
                        font_size: "32sp"
                        size_hint_x: None
                        width: "42dp"

                    MDBoxLayout:
                        orientation: "vertical"

                        MDLabel:
                            text: "ONNX Model"
                            bold: True
                            adaptive_height: True

                        MDLabel:
                            id: model_name
                            text: "No model selected"
                            theme_text_color: "Secondary"
                            font_style: "Caption"
                            shorten: True
                            adaptive_height: True

                    MDRaisedButton:
                        text: "SELECT"
                        size_hint_x: None
                        width: "90dp"
                        on_release: app.open_file_manager("model")

                MDLabel:
                    text: "02  SOURCE FACE"
                    font_style: "Subtitle1"
                    bold: True
                    adaptive_height: True

                MDCard:
                    orientation: "horizontal"
                    padding: "12dp"
                    spacing: "10dp"
                    size_hint_y: None
                    height: "90dp"
                    radius: [16, 16, 16, 16]
                    elevation: 1

                    MDIcon:
                        icon: "account-circle"
                        theme_text_color: "Custom"
                        text_color: app.theme_cls.primary_color
                        font_size: "32sp"
                        size_hint_x: None
                        width: "42dp"

                    MDBoxLayout:
                        orientation: "vertical"

                        MDLabel:
                            text: "Source Image"
                            bold: True
                            adaptive_height: True

                        MDLabel:
                            id: source_name
                            text: "Choose a face image"
                            theme_text_color: "Secondary"
                            font_style: "Caption"
                            shorten: True
                            adaptive_height: True

                    MDRaisedButton:
                        text: "SELECT"
                        size_hint_x: None
                        width: "90dp"
                        on_release: app.open_file_manager("source")

                MDLabel:
                    text: "03  TARGET FILE"
                    font_style: "Subtitle1"
                    bold: True
                    adaptive_height: True

                MDCard:
                    orientation: "horizontal"
                    padding: "12dp"
                    spacing: "10dp"
                    size_hint_y: None
                    height: "90dp"
                    radius: [16, 16, 16, 16]
                    elevation: 1

                    MDIcon:
                        icon: "image-multiple"
                        theme_text_color: "Custom"
                        text_color: app.theme_cls.primary_color
                        font_size: "32sp"
                        size_hint_x: None
                        width: "42dp"

                    MDBoxLayout:
                        orientation: "vertical"

                        MDLabel:
                            text: "Target Image / Video"
                            bold: True
                            adaptive_height: True

                        MDLabel:
                            id: target_name
                            text: "Choose target media"
                            theme_text_color: "Secondary"
                            font_style: "Caption"
                            shorten: True
                            adaptive_height: True

                    MDRaisedButton:
                        text: "SELECT"
                        size_hint_x: None
                        width: "90dp"
                        on_release: app.open_file_manager("target")

                MDLabel:
                    text: "04  PROCESSING"
                    font_style: "Subtitle1"
                    bold: True
                    adaptive_height: True

                MDCard:
                    orientation: "vertical"
                    padding: "16dp"
                    spacing: "12dp"
                    size_hint_y: None
                    height: "125dp"
                    radius: [16, 16, 16, 16]
                    elevation: 1

                    MDLabel:
                        id: status_label
                        text: "Ready to start"
                        bold: True
                        adaptive_height: True

                    MDProgressBar:
                        id: progress_bar
                        value: 0
                        size_hint_y: None
                        height: "5dp"

                    MDLabel:
                        id: status_detail
                        text: "Select all three files to continue."
                        theme_text_color: "Secondary"
                        font_style: "Caption"
                        adaptive_height: True

                MDRaisedButton:
                    id: swap_button
                    text: "START FACE SWAPPING"
                    icon: "swap-horizontal"
                    size_hint_x: 1
                    height: "55dp"
                    on_release: app.run_swap()

                MDLabel:
                    text: "Your files are processed locally using your AI model."
                    halign: "center"
                    theme_text_color: "Secondary"
                    font_style: "Caption"
                    adaptive_height: True

                Widget:
                    size_hint_y: None
                    height: "20dp"
'''


class FaceSwapApp(MDApp):
    MODEL_EXTENSIONS = [".onnx"]
    IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp", ".bmp"]
    TARGET_EXTENSIONS = [
        ".jpg", ".jpeg", ".png", ".webp", ".bmp",
        ".mp4", ".mov", ".avi", ".mkv", ".webm"
    ]

    def build(self):
        self.title = "Offline FaceSwap AI"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "DeepPurple"
        self.theme_cls.accent_palette = "Purple"

        self.engine = FaceSwapEngine()
        self.selected_model = None
        self.selected_source = None
        self.selected_target = None
        self.current_mode = None
        self.file_manager = None
        self.processing = False
        self.copying_model = False

        self.store = JsonStore(os.path.join(self.user_data_dir, "settings.json"))
        root = Builder.load_string(KV)
        Clock.schedule_once(self.restore_saved_model, 0.5)
        Clock.schedule_once(self.check_storage_access, 1.0)
        return root

    @staticmethod
    def is_android():
        from kivy.utils import platform
        return platform == "android"

    def has_storage_access(self):
        if not self.is_android():
            return True
        try:
            from jnius import autoclass
            Environment = autoclass("android.os.Environment")
            return bool(Environment.isExternalStorageManager())
        except Exception:
            return False

    def request_storage_access(self):
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            Settings = autoclass("android.provider.Settings")
            Uri = autoclass("android.net.Uri")
            activity = PythonActivity.mActivity
            package_uri = Uri.parse("package:" + activity.getPackageName())
            try:
                intent = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
                intent.setData(package_uri)
                activity.startActivity(intent)
            except Exception:
                intent = Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)
                activity.startActivity(intent)
            self.set_status(
                "Allow file access",
                "Enable 'Allow access to manage all files' for FaceSwap, then return here."
            )
        except Exception as error:
            self.set_status("Storage permission unavailable", str(error))

    def check_storage_access(self, *_args):
        if self.is_android() and not self.has_storage_access():
            self.set_status(
                "File access permission needed",
                "Tap SELECT. Android will open this app's file-access setting."
            )

    def restore_saved_model(self, *_args):
        try:
            if self.store.exists("model"):
                saved_path = self.store.get("model").get("path")
                if saved_path and os.path.isfile(saved_path):
                    self.selected_model = saved_path
                    self.root.ids.model_name.text = os.path.basename(saved_path)
                    self.set_status("Model ready", "Saved ONNX model is available.")
        except Exception as error:
            self.set_status("Could not restore model", str(error))

    def get_start_path(self):
        if self.is_android():
            candidates = [
                "/storage/emulated/0/Download",
                "/storage/emulated/0/Downloads",
                "/storage/emulated/0",
            ]
        else:
            home = str(Path.home())
            candidates = [os.path.join(home, "Downloads"), home]
        for path in candidates:
            if os.path.isdir(path):
                return path
        return str(Path.home())

    def open_file_manager(self, mode):
        if self.processing or self.copying_model:
            return
        self.current_mode = mode

        if self.is_android() and not self.has_storage_access():
            self.request_storage_access()
            return

        extensions = {
            "model": self.MODEL_EXTENSIONS,
            "source": self.IMAGE_EXTENSIONS,
            "target": self.TARGET_EXTENSIONS,
        }.get(mode, [])

        try:
            self.close_file_manager()
            self.file_manager = MDFileManager(
                exit_manager=self.close_file_manager,
                select_path=self.select_path,
                preview=False,
                ext=extensions,
            )
            self.file_manager.show(self.get_start_path())
            self.set_status(
                "Choose " + mode + " file",
                "Browse folders here and select a supported file."
            )
        except Exception as error:
            self.set_status("File manager error", str(error))

    def select_path(self, path):
        if os.path.isdir(path):
            self.set_status("Choose a file", "Open a folder, then select a file.")
            return

        extension = os.path.splitext(path)[1].lower()
        allowed = {
            "model": self.MODEL_EXTENSIONS,
            "source": self.IMAGE_EXTENSIONS,
            "target": self.TARGET_EXTENSIONS,
        }.get(self.current_mode, [])

        if extension not in allowed:
            self.set_status("Unsupported file", "Choose a supported file type.")
            return
        if not os.path.isfile(path) or not os.access(path, os.R_OK):
            self.set_status(
                "Cannot read file",
                "The app cannot access this file. Check file-access permission."
            )
            return

        mode = self.current_mode
        self.close_file_manager()

        if mode == "model":
            self.copying_model = True
            self.root.ids.swap_button.disabled = True
            self.set_status(
                "Preparing ONNX model...",
                "Copying the model into the app's private storage."
            )
            threading.Thread(
                target=self.copy_model_worker,
                args=(path,),
                daemon=True
            ).start()
        elif mode == "source":
            self.selected_source = path
            self.root.ids.source_name.text = os.path.basename(path)
            self.set_status("Source image selected", os.path.basename(path))
        elif mode == "target":
            self.selected_target = path
            self.root.ids.target_name.text = os.path.basename(path)
            self.set_status("Target file selected", os.path.basename(path))

    def copy_model_worker(self, source_path):
        try:
            model_dir = os.path.join(self.user_data_dir, "models")
            os.makedirs(model_dir, exist_ok=True)
            destination = os.path.join(model_dir, os.path.basename(source_path))
            if os.path.abspath(source_path) != os.path.abspath(destination):
                shutil.copyfile(source_path, destination)
            if not os.path.isfile(destination):
                raise OSError("The model copy did not complete.")
            self.store.put("model", path=destination)
            Clock.schedule_once(lambda dt: self.finish_model_copy(destination, None))
        except Exception as error:
            message = str(error)
            Clock.schedule_once(lambda dt: self.finish_model_copy(None, message))

    def finish_model_copy(self, destination, error):
        self.copying_model = False
        self.root.ids.swap_button.disabled = False
        if error:
            self.set_status("Model copy failed", error)
            return
        self.selected_model = destination
        self.root.ids.model_name.text = os.path.basename(destination)
        self.set_status("ONNX model selected", "Model copied and saved inside the app.")

    def close_file_manager(self, *args):
        manager = self.file_manager
        self.file_manager = None
        if manager:
            try:
                manager.close()
            except Exception:
                pass

    def set_status(self, title, detail):
        if self.root:
            self.root.ids.status_label.text = str(title)
            self.root.ids.status_detail.text = str(detail)

    def show_info(self):
        self.set_status(
            "Offline FaceSwap AI",
            "Files are selected in the app. Processing uses the installed AI engine."
        )

    def run_swap(self):
        if self.processing or self.copying_model:
            return
        files = [self.selected_model, self.selected_source, self.selected_target]
        if not all(files):
            self.set_status(
                "Files missing",
                "Select the ONNX model, source face and target file."
            )
            return
        for file_path in files:
            if not os.path.isfile(file_path):
                self.set_status(
                    "File unavailable",
                    "A selected file cannot be accessed. Please select it again."
                )
                return

        self.processing = True
        self.root.ids.swap_button.disabled = True
        self.root.ids.progress_bar.value = 10
        self.set_status(
            "Processing your media...",
            "Please wait. Keep the app open while processing."
        )
        threading.Thread(
            target=self.process_in_background,
            args=tuple(files),
            daemon=True
        ).start()

    def process_in_background(self, model, source, target):
        try:
            ok, message = self.engine.process(model, source, target)
        except Exception as error:
            ok, message = False, str(error)
        Clock.schedule_once(lambda dt: self.finish_processing(ok, message))

    def finish_processing(self, ok, message):
        self.processing = False
        self.root.ids.swap_button.disabled = False
        self.root.ids.progress_bar.value = 100 if ok else 0
        self.set_status(
            "Face swap completed!" if ok else "Processing failed",
            str(message)
        )


if __name__ == "__main__":
    FaceSwapApp().run()
