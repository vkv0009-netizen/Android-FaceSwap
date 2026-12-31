
import os
import threading
from pathlib import Path

from kivy.clock import Clock
from kivy.lang import Builder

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
                        text: "Create something\\namazing."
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

        return Builder.load_string(KV)

    def open_file_manager(self, mode):
        if self.processing:
            return

        self.current_mode = mode

        start_path = os.environ.get(
            "EXTERNAL_STORAGE",
            "/storage/emulated/0"
        )

        if not os.path.isdir(start_path):
            start_path = str(Path.home())

        try:
            self.file_manager = MDFileManager(
                exit_manager=self.close_file_manager,
                select_path=self.select_path,
                preview=False,
            )

            self.file_manager.show(start_path)

        except Exception as error:
            self.set_status(
                "File manager error",
                str(error)
            )

    def select_path(self, path):

        if os.path.isdir(path):
            self.set_status(
                "Invalid selection",
                "Please select a file."
            )
            return

        if self.current_mode == "model":
            self.selected_model = path
            self.root.ids.model_name.text = os.path.basename(path)

        elif self.current_mode == "source":
            self.selected_source = path
            self.root.ids.source_name.text = os.path.basename(path)

        elif self.current_mode == "target":
            self.selected_target = path
            self.root.ids.target_name.text = os.path.basename(path)

        self.set_status(
            "File selected successfully",
            os.path.basename(path)
        )

        self.close_file_manager()

    def close_file_manager(self, *args):
        if self.file_manager:
            self.file_manager.close()
            self.file_manager = None

    def set_status(self, title, detail):

        self.root.ids.status_label.text = title
        self.root.ids.status_detail.text = detail

    def show_info(self):
        self.set_status(
            "Offline FaceSwap AI",
            "AI processing depends on the installed Android runtime."
        )

    def run_swap(self):

        if self.processing:
            return

        files = [
            self.selected_model,
            self.selected_source,
            self.selected_target
        ]

        if not all(files):
            self.set_status(
                "Files missing",
                "Select the model, source face and target file."
            )
            return

        for file_path in files:
            if not os.path.isfile(file_path):
                self.set_status(
                    "File unavailable",
                    "One of your selected files cannot be accessed."
                )
                return

        self.processing = True

        self.root.ids.swap_button.disabled = True
        self.root.ids.progress_bar.value = 50

        self.set_status(
            "Processing your media...",
            "Please wait. Do not close the application."
        )

        threading.Thread(
            target=self.process_in_background,
            daemon=True
        ).start()

    def process_in_background(self):

        try:
            ok, message = self.engine.process(
                self.selected_model,
                self.selected_source,
                self.selected_target
            )

        except Exception as error:
            ok = False
            message = str(error)

        Clock.schedule_once(
            lambda dt: self.finish_processing(ok, message)
        )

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
