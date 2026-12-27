"""Teach the system a person: python register_face.py "Full Name" photo.jpg"""
import sys
from pathlib import Path

import cv2

from vision import Vision

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    name, path = sys.argv[1].strip(), sys.argv[2]
    image = cv2.imread(path)
    if not name or image is None:
        raise SystemExit("Give a name and a photo that can be opened.")
    problem = Vision(Path(__file__).parent / "faces.npz").register(name, image)
    if problem:
        raise SystemExit(problem)
    print(f"Saved {name}. Restart the server to use it.")
