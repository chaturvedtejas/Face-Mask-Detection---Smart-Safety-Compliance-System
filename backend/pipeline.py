import cv2
import numpy as np
import tensorflow as tf
from database import insert_log
from utils.recognition import FaceRecognition
import os

class CompliancePipeline:
    """Orchestrates real-time face detection, mask classification, and identity recognition."""
    
    def __init__(self, model_path='models/mask_detector_tf.h5'):
        # 1. Load Mask Classification Model (TensorFlow/Keras)
        if os.path.exists(model_path):
            self.mask_model = tf.keras.models.load_model(model_path)
            print(f"Loaded mask detector from {model_path}")
        else:
            print(f"Warning: {model_path} not found. Running with null-model for now.")
            self.mask_model = None

        # 2. Initialize Face Recognition (InsightFace)
        self.recognizer = FaceRecognition()
        
        # 3. Define classes
        self.classes = ["Proper Mask", "Improper Mask", "No Mask"]
        self.colors = [(0, 255, 0), (0, 255, 255), (0, 0, 255)] # Green, Yellow, Red

    def process_frame(self, frame):
        """Processes a single video frame for safety compliance."""
        # Detect faces using the recognizer (InsightFace includes detection)
        faces = self.recognizer.get_faces(frame)
        
        for face in faces:
            # Get bounding box and embedding
            bbox = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox
            embedding = face.embedding
            
            # 1. Classify Mask Status
            mask_status = "Unknown"
            confidence = 0.0
            
            if self.mask_model:
                # Crop and preprocess face for mask model
                face_crop = frame[max(0, y1):y2, max(0, x1):x2]
                if face_crop.size > 0:
                    face_crop = cv2.resize(face_crop, (224, 224))
                    face_crop = np.expand_dims(face_crop, axis=0) # Batch dimension
                    
                    preds = self.mask_model.predict(face_crop, verbose=0)
                    class_idx = np.argmax(preds[0])
                    mask_status = self.classes[class_idx]
                    confidence = float(preds[0][class_idx])
            
            # 2. Recognize Identity
            identity = self.recognizer.recognize_face(embedding)
            
            # 3. Log event into database if violation occurs
            # We add a simple "Proper Mask" check to log all or just violations
            insert_log(identity, mask_status, confidence)
            
            # 4. Draw visual overlays
            color = self.colors[self.classes.index(mask_status)] if mask_status in self.classes else (255, 255, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            label = f"{identity} | {mask_status} ({confidence:.1%})"
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
        return frame

if __name__ == "__main__":
    # Test script for the pipeline
    cap = cv2.VideoCapture(0)
    pipeline = CompliancePipeline()
    
    print("Pipeline running. Press 'q' to exit.")
    while True:
        ret, frame = cap.read()
        if not ret: break
        
        p_frame = pipeline.process_frame(frame)
        cv2.imshow("Safety Compliance Feed", p_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()
