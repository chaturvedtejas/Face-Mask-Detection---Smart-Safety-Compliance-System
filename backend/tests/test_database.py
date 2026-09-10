import pytest
from backend.database import insert_log, get_logs, get_stats

def test_insert_log(test_db):
    """Test inserting a single log entry."""
    insert_log("Test User", "Proper Mask", 0.95)
    logs = get_logs(limit=1)
    assert len(logs) == 1
    assert logs[0][1] == "Test User"
    assert logs[0][2] == "Proper Mask"
    assert logs[0][3] == 0.95

def test_get_logs(test_db):
    """Test fetching multiple logs with filters."""
    insert_log("Alice", "Proper Mask", 0.99)
    insert_log("Bob", "No Mask", 0.85)
    
    # Fetch all
    logs = get_logs()
    assert len(logs) >= 2
    
    # Filter by name
    alice_logs = get_logs(person="Alice")
    assert any(log[1] == "Alice" for log in alice_logs)

def test_get_stats(test_db):
    """Test generating compliance statistics."""
    # Reset or count current
    initial_stats = get_stats()
    
    insert_log("John", "Proper Mask", 0.90)
    insert_log("Jane", "No Mask", 0.80)
    
    stats = get_stats()
    assert stats['total'] == initial_stats['total'] + 2
    assert stats['violations'] == initial_stats['violations'] + 1
    assert stats['compliance'] > 0
