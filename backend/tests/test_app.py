import pytest
import json

def test_stats_endpoint(client):
    """Test the /api/stats endpoint."""
    response = client.get('/api/stats')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert "total" in data
    assert "violations" in data
    assert "compliance" in data

def test_logs_endpoint(client):
    """Test the /api/logs endpoint."""
    response = client.get('/api/logs?limit=5')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)
    if len(data) > 0:
        assert "name" in data[0]
        assert "mask_status" in data[0]

def test_video_feed_endpoint(client):
    """Test the /video_feed endpoint exists and returns MJPEG stream."""
    # We only check if it returns a response (MJPEG is streaming, so we might not want to wait)
    response = client.get('/video_feed')
    assert response.status_code == 200
    assert "multipart/x-mixed-replace" in response.content_type
