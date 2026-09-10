import pytest
import os
import sqlite3
import numpy as np
import cv2
from backend.app import app
from backend.database import init_db

@pytest.fixture(scope="module")
def test_db():
    """Create a temporary database for testing."""
    db_path = "test_compliance.db"
    # Ensure a fresh start
    if os.path.exists(db_path):
        os.remove(db_path)
    
    # Overwrite the DB_PATH in database.py for testing
    import backend.database as db
    original_path = db.DB_PATH
    db.DB_PATH = db_path
    
    db.init_db()
    
    yield db_path
    
    # Teardown
    if os.path.exists(db_path):
        os.remove(db_path)
    db.DB_PATH = original_path

@pytest.fixture
def client(test_db):
    """Flask test client fixture."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def sample_image():
    """Generate a dummy image for pipeline testing."""
    # Create a 640x480 black image
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    # Draw a white rectangle (simulating a face)
    cv2.rectangle(img, (200, 200), (400, 400), (255, 255, 255), -1)
    return img
