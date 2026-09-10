# Smart Safety Compliance System

A comprehensive end-to-end safety monitoring system featuring multi-class face mask detection, person identification, and a real-time analytics dashboard.

## Features
- **Face Mask Detection**: Classifies Proper, Improper, and No Mask.
- **Face Recognition**: Identifies registered individuals using ArcFace embeddings.
- **Real-time Processing**: OpenCV-based video feed with visual overlays.
- **Analytics Dashboard**: React-based UI with live stats and trends.
- **Compliance Logging**: Automatic event storage in SQLite.

## Project Structure
- `backend/`: Flask server and database logic.
- `frontend/`: React dashboard (Vite).
- `models/`: Detection and recognition model weights.
- `dataset/`: Training data structure.
- `utils/`: Recognition and helper modules.

## Setup Instructions

### 1. Prerequisites
- Python 3.9+
- Node.js & npm

### 2. Backend Setup
```bash
# Navigate to project root
pip install -r requirements.txt

# (Optional) Train the model if you have a dataset
python train_mask_detector.py

# Start the Flask server
cd backend
python app.py
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. Face Registration
- Add face images to `m:/@#@placement/face mask/dataset/faces/`
- Use the `FaceHandler.register_user` method in `utils/recognition.py` to add users to the system.

## Usage
1. Ensure the backend is running on `http://localhost:5000`.
2. Open the frontend in your browser (usually `http://localhost:5173`).
3. The dashboard will show the live feed and compliance statistics.
