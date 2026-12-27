from datetime import datetime, timedelta

import numpy as np
import pytest

from app import create_app
from database import LogBook
from vision import EventFilter, Face, MaskClassifier, Vision, crop_face

BOX = (10, 10, 60, 60)
FRAME = np.zeros((120, 160, 3), "uint8")


class FakeVision:
    faces = []

    def analyse(self, image):
        return self.faces


@pytest.fixture
def book(tmp_path):
    return LogBook(tmp_path / "logs.db")


def test_empty_database(book):
    client = create_app(FakeVision(), book).test_client()
    assert client.get("/api/stats").json == {"total": 0, "violations": 0, "distribution": {}, "hourly_trends": {},
                                             "compliance": None, "camera_connected": False}
    assert client.get("/api/logs").json == []


def test_stats(book):
    book.add("Asha", "Proper Mask", 0.9)
    book.add("Unknown", "No Mask", 0.9)
    book.add("Unknown", "No Mask", 0.9, datetime.now() - timedelta(days=1))
    stats = book.stats()
    assert (stats["total"], stats["violations"], stats["compliance"]) == (3, 2, 33.3)
    assert list(stats["hourly_trends"].values()) == [1]  # today only


def test_search_and_limit(book):
    for name in ("Asha", "Ravi", "50% Off"):
        book.add(name, "No Mask", 0.9)
    client = create_app(FakeVision(), book).test_client()
    assert [row["name"] for row in client.get("/api/logs?person=ASH").json] == ["Asha"]
    assert [row["name"] for row in client.get("/api/logs?person=%25").json] == ["50% Off"]
    assert len(client.get("/api/logs?limit=-5").json) == 1
    assert len(client.get("/api/logs?limit=abc").json) == 3


def test_a_person_in_view_is_logged_once(book):
    vision = FakeVision()
    camera = create_app(vision, book).extensions["camera"]
    vision.faces = [Face(BOX, "No Mask", 0.9)]
    for i in range(60):
        camera.handle(FRAME.copy(), i / 30)
    assert len(book.latest()) == 1
    assert next(camera.stream()).startswith(b"--frame")


def test_unsure_is_not_logged():
    events = EventFilter()
    assert not any(events.new_events([Face(BOX, "Unsure", 0.4)], i / 30) for i in range(30))


def test_real_models_run(tmp_path):
    chances = MaskClassifier().predict(crop_face(FRAME, (0, 0, 40, 40)))
    assert chances.sum() == pytest.approx(1, abs=0.01)
    assert Vision(tmp_path / "faces.npz").analyse(FRAME) == []
