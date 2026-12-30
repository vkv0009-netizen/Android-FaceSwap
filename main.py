```py
from kivymd.app import MDApp
from kivy.lang import Builder
from kivymd.uix.filemanager import MDFileManager
from engine import FaceSwapEngine
import os

KV = '''
MDScreen:
    MDBoxLayout:
        orientation: 'vertical'
        padding: "20dp"
        spacing: "20dp"

    MDLabel:
        text: "Offline FaceSwap AI"
        halign: "center"
        font_style: "H4"
        size_hint_y: None
        height: "80dp"

    MDLabel:
        id: status_label
        text: "Status: Waiting for Model..."
        halign: "center"
        theme_text_color: "Secondary"

    MDBoxLayout:
        adaptive_height: True
        spacing: "10dp"
        MDRaisedButton:
            text: "1. Load Model (.onnx)"
            on_release: app.open_file_manager('model')
        MDRaisedButton:
            text: "2. Select Source Face"
            on_release: app.open_file_manager('source')
        MDRaisedButton:
            text: "3. Select Target (Img/Vid)"
            on_release: app.open_file_manager('target')

    MDRaisedButton:
        text: "START SWAPPING"
        pos_hint: {"center-x": .5}
        on_release: app.run_swap()
        md_bg_color: 0, 0.7, 0.3, 1

    MDLabel:
        text: "Note: Models should be placed in /sdcard/Download/ for easiest access."
        halign: "center"
        font_style: "Caption"
📋 copy
'''

class FaceSwapApp(MDApp):
    def build(self):
        self.engine = FaceSwapEngine()
        self.selected_model = None
        self.selected_source = None
        self.selected_target = None
        return Builder.load_string(KV)

def open_file_manager(self, mode):
    self.current_mode = mode
    self.file_manager = MDFileManager(
        exit_on_close=True,
        select_by="single",
        title=f"Select {mode} file",
        main_storage_path=os.environ.get('EXTERNAL_STORAGE', '/sdcard/'),
    )
    self.file_manager.bind(on_save=self.save_path)
    self.file_manager.show()

def save_path(self, data):
    path = data.get('selection_path')
    if self.current_mode == 'model':
        self.selected_model = path
        self.root.ids.status_label.text = f"Model Selected: {os.path.basename(path)}"
    elif self.current_mode == 'source':
        self.selected_source = path
        self.root.ids.status_label.text = f"Source Selected: {os.path.basename(path)}"
    elif self.current_mode == 'target':
        self.selected_target = path
        self.root.ids.status_label.text = f"Target Selected: {os.path.basename(path)}"

def run_swap(self):
    if not self.selected_model or not self.selected_source or not self.selected_target:
        self.root.ids.status_label.text = "Error: Please select all files first!"
        return

    try:
        self.root.
def run_swap(self):
        if not self.selected_model or not self.selected_source or not self.selected_target:
            self.root.ids.status_label.text = "Error: Please select all files first!"
            return

        try:
            self.root.ids.status_label.text = "Processing... please wait."
            
            # Load the model via the engine
            if not self.engine.load_model(self.selected_model):
                self.root.ids.status_label.text = "Error: Could not load .onnx model."
                return

            # Handle output path based on file type
            if self.selected_target.lower().endswith(('.mp4', '.avi', '.mov')):
                output_path = "swapped_video.mp4"
                success = self.engine.process_video(self.selected_target, self.selected_source, output_path)
            else:
                # It's an image
                target_img = cv2.imread(self.selected_target)
                source_img = cv2.imread(self.selected_source)
                
                # We need the actual face object from the source
                source_faces = self.engine.app.get(source_img)
                if not source_faces:
                    self.root.ids.status_label.text = "Error: No face found in source image."
                    return
                
                result = self.engine.swap_all_faces(target_img, source_faces[0])
                cv2.imwrite("swapped_image.jpg", result)
                success = True

            if success:
                self.root.ids.status_label.text = "Success! File saved to app directory."
            else:
                self.root.ids.status_label.text = "Processing failed."

        except Exception as e:
            self.root.ids.status_label.text = f"Unexpected Error: {str(e)}"
        
