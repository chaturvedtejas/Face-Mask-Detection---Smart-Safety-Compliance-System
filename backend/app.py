from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import cv2
import threading
from database import get_logs, get_stats, init_db
from pipeline import CompliancePipeline
import os

app = Flask(__name__)
CORS(app)

# Initialize Database and Pipeline
init_db()
pipeline = CompliancePipeline()

# Global camera and lock for streaming
camera = cv2.VideoCapture(0)
lock = threading.Lock()

def generate_frames():
    """Video streaming generator function."""
    while True:
        with lock:
            success, frame = camera.read()
            if not success:
                break
            
            # Run inference pipeline
            frame = pipeline.process_frame(frame)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/video_feed')
def video_feed():
    """Video streaming route. Use this in the <img src=...> on the frontend."""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/stats', methods=['GET'])
def stats():
    """API endpoint to fetch compliance statistics."""
    try:
        data = get_stats()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/logs', methods=['GET'])
def logs():
    """API endpoint to fetch detection logs with optional filtering."""
    limit = request.args.get('limit', default=100, type=int)
    person = request.args.get('person', default=None)
    try:
        data = get_logs(limit=limit, person=person)
        # Convert to list of dicts for JSON serialization
        log_list = []
        for row in data:
            log_list.append({
                "id": row[0],
                "name": row[1],
                "mask_status": row[2],
                "confidence": row[3],
                "timestamp": row[4]
            })
        return jsonify(log_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Start Flask server
    # Multi-threaded is required for streaming while handling API calls
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
