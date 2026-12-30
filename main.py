import os
from pathlib import Path

from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.filemanager import MDFileManager

from Engine import FaceSwapEngine

KV = r'''
MDScreen:
    MDBoxLayout:
        orientation: "vertical"
        padding: "20dp"
        spacing: "16dp"

        MDLabel:
            text: "Offline FaceSwap AI"
            halign: "center"
            font_style: "H5"
            size_hint_y: None
            height: "64dp"

        MDLabel:
            id: status_label
            text: "Status: Select your model and images"
            halign: "center"
            adaptive_height: True

        MDRaisedButton:
            text: "1. Select ONNX model"
            pos_hint: {"center_x": .5}
            on_release: app.open_file_manager("model")

        MDRaisedButton:
            text: "2. Select source face image"
            pos_hint: {"center_x": .5}
            on_release: app.open_file_manager("source")

        MDRaisedButton:
            text: "3. Select target image or video"
            pos_hint: {"center_x": .5}
            on_release: app.open_file_manager("target")

        MDRaisedButton:
            text: "START SWAPPING"
            pos_hint: {"center_x": .5}
            on_release: app.run_swap()

        Widget:
            size_hint_y: 1

        MDLabel:
            text: "Processing support depends on an Android-compatible AI runtime."
            halign: "center"
            theme_text_color: "Secondary"
            adaptive_height: True
'''


class FaceSwapApp(MDApp):
    def build(self):
        self.title = "Offline FaceSwap AI"
        self.engine = FaceSwapEngine()
        self.selected_model = None
        self.selected_source = None
        self.selected_target = None
        self.current_mode = None
        self.file_manager = None
        return Builder.load_string(KV)

    def open_file_manager(self, mode):
        self.current_mode = mode
        start_path = os.environ.get("EXTERNAL_STORAGE", "/storage/emulated/0")
        if not os.path.isdir(start_path):
            start_path = str(Path.home())
        self.file_manager = MDFileManager(
            exit_manager=self.close_file_manager,
            select_path=self.select_path,
            preview=False,
        )
        self.file_manager.show(start_path)

    def select_path(self, path):
        if os.path.isdir(path):
            self.set_status("Please select a file, not a folder.")
            return
        if self.current_mode == "model":
            self.selected_model = path
        elif self.current_mode == "source":
            self.selected_source = path
        elif self.current_mode == "target":
            self.selected_target = path
        self.set_status(f"{self.current_mode.title()} selected: {os.path.basename(path)}")
        self.close_file_manager()

    def close_file_manager(self, *args):
        if self.file_manager:
            self.file_manager.close()
            self.file_manager = None

    def set_status(self, message):
        if self.root and "status_label" in self.root.ids:
            self.root.ids.status_label.text = message

    def run_swap(self):
        if not all((self.selected_model, self.selected_source, self.selected_target)):
            self.set_status("Please select the model, source face, and target file first.")
            return
        self.set_status("Checking Android AI runtime...")
        ok, message = self.engine.process(
            self.selected_model, self.selected_source, self.selected_target
        )
        self.set_status(message if ok else f"Cannot process: {message}")


if __name__ == "__main__":
    FaceSwapApp().run()
