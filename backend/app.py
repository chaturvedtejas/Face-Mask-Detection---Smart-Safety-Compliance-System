"""Face mask checker: reads a camera, saves results and serves them to the dashboard."""
import logging
import os
import threading
import time
from pathlib import Path

import cv2
from flask import Flask, Response, jsonify, request, send_from_directory

from database import LogBook
from vision import EventFilter, Vision, draw

log = logging.getLogger(__name__)
HERE = Path(__file__).parent
DASHBOARD = HERE.parent / "frontend" / "dist"


class Camera:
    """One background thread reads the camera, however many people watch."""

    def __init__(self, vision, book):
        self.vision, self.book = vision, book
        self.filter = EventFilter(every=float(os.getenv("LOG_EVERY_SEC", "10")))
        self.jpeg = None
        self.connected = False
        self.new_frame = threading.Condition()

    def handle(self, frame, now):
        faces = self.vision.analyse(frame)
        for face in self.filter.new_events(faces, now):
            self.book.add(face.person, face.label, face.confidence)
        with self.new_frame:
            self.jpeg = cv2.imencode(".jpg", draw(frame, faces))[1].tobytes()
            self.new_frame.notify_all()

    def run(self, source):
        live = source.isdigit() or "://" in source
        while True:
            capture = cv2.VideoCapture(int(source) if source.isdigit() else source)
            pause = 0 if live else 1 / (capture.get(cv2.CAP_PROP_FPS) or 25)
            while True:
                started = time.monotonic()
                ok, frame = capture.read()
                self.connected = ok
                if not ok:
                    break
                try:
                    self.handle(frame, started)
                except Exception:
                    log.exception("A frame could not be processed")
                time.sleep(max(0, pause - (time.monotonic() - started)))
            capture.release()
            if not live:
                log.info("The video has ended")
                return
            log.warning("The camera is not available. Trying again in 5 seconds.")
            time.sleep(5)

    def stream(self):
        while True:
            with self.new_frame:
                self.new_frame.wait(timeout=5)
                jpeg = self.jpeg
            if jpeg:
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"


def create_app(vision, book):
    app = Flask(__name__, static_folder=None)
    camera = app.extensions["camera"] = Camera(vision, book)

    @app.get("/video_feed")
    def video_feed():
        return Response(camera.stream(), mimetype="multipart/x-mixed-replace; boundary=frame")

    @app.get("/api/stats")
    def stats():
        return jsonify(book.stats() | {"camera_connected": camera.connected})

    @app.get("/api/logs")
    def logs():
        limit = min(max(request.args.get("limit", 100, type=int), 1), 500)
        return jsonify(book.latest(limit, request.args.get("person", "").strip()))

    @app.get("/")
    @app.get("/<path:name>")
    def dashboard(name="index.html"):
        if not DASHBOARD.exists():
            return "Build the dashboard first: cd frontend && npm install && npm run build", 404
        return send_from_directory(DASHBOARD, name)

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app = create_app(Vision(HERE / "faces.npz"), LogBook(os.getenv("DB_PATH", HERE / "compliance.db")))
    threading.Thread(target=app.extensions["camera"].run, args=(os.getenv("CAMERA", "0"),), daemon=True).start()
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")), threaded=True)
