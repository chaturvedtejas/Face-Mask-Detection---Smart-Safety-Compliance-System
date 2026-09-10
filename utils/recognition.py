import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis
from scipy.spatial.distance import cosine
import os

class FaceRecognition:
    """Manages face detection and identification using ArcFace embeddings."""
    
    def __init__(self, model_name='antelopev2', det_size=(640, 640)):
        # Initialize the FaceAnalysis application
        self.app = FaceAnalysis(name=model_name)
        self.app.prepare(ctx_id=0, det_size=det_size)
        
        # Load known faces from dataset/faces folder
        self.known_embeddings = {}
        self.load_known_faces()
        self.threshold = 0.5 # Cosine distance threshold for "Unknown"

    def load_known_faces(self, faces_dir='dataset/faces'):
        """Loads registration photos from the specified directory and generates embeddings."""
        if not os.path.exists(faces_dir):
            os.makedirs(faces_dir)
            return
            
        for person_image in os.listdir(faces_dir):
            if person_image.endswith(('.jpg', '.png', '.jpeg')):
                name = os.path.splitext(person_image)[0]
                img_path = os.path.join(faces_dir, person_image)
                img = cv2.imread(img_path)
                
                faces = self.app.get(img)
                if len(faces) > 0:
                    # Store the embedding of the first face found in the image
                    self.known_embeddings[name] = faces[0].embedding
                    print(f"Registered: {name}")

    def get_embedding(self, face_image):
        """Generates embedding for a single cropped face image."""
        # Note: InsightFace prefers full frames for its own detector, 
        # but we can pass small crops if needed (though accuracy might vary)
        faces = self.app.get(face_image)
        if len(faces) > 0:
            return faces[0].embedding
        return None

    def recognize_face(self, face_embedding):
        """Matches a provided embedding against the database of known faces."""
        if not self.known_embeddings:
            return "Unknown"
            
        best_match = "Unknown"
        min_dist = float('inf')
        
        for name, known_emb in self.known_embeddings.items():
            dist = cosine(face_embedding, known_emb)
            if dist < min_dist and dist < self.threshold:
                min_dist = dist
                best_match = name
        
        return best_match

    def get_faces(self, frame):
        """Detects and returns face objects with embeddings from a full frame."""
        return self.app.get(frame)

if __name__ == "__main__":
    # Test script for face recognition
    recognizer = FaceRecognition()
    print("Recognition system ready.")
