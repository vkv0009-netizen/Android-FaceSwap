import cv2
import numpy as np
import os
from insightface.app import FaceAnalysis
from insightface.model_zoo import get_model

class FaceSwapEngine:
    def __init__(self):
        try:
            self.app = FaceAnalysis(name='buffalo_l') 
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            self.swapper = None
        except Exception as e:
            print(f"Initialization error: {e}")

    def load_model(self, path):
        try:
            if os.path.exists(path):
                self.swapper = get_model(path)
                return True
            return False
        except Exception as e:
            print(f"Model load error: {e}")
            return False

    def swap_all_faces(self, target_img, source_face):
        if self.swapper is None:
            return target_img
        
        target_faces = self.app.get(target_img)
        result = target_img.copy()
        for face in target_faces:
            result = self.swapper.get(result, face, source_face, paste_back=True)
        return result

    def process_video(self, video_path, source_img_path, output_path):
        try:
            cap = cv2.VideoCapture(video_path)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            source_img = cv2.imread(source_img_path)
            source_faces = self.app.get(source_img)
            if not source_faces: return False
            source_face = source_faces[0]

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret: break
                processed_frame = self.swap_all_faces(frame, source_face)
                out.write(processed_frame)
            
            cap.release()
            out.release()
            return True
        except Exception as e:
            print(f"Video processing error: {e}")
            return False
