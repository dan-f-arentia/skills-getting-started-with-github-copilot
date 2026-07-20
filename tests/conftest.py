"""
Pytest configuration and fixtures for FastAPI endpoint tests.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """
    Fixture that provides a TestClient connected to the FastAPI app.
    
    Returns:
        TestClient: A test client for making HTTP requests to the app.
    """
    return TestClient(app)


@pytest.fixture
def reset_activities():
    """
    Fixture that resets activities to a known state before and after each test.
    
    This ensures test isolation by providing a clean slate of activities
    for each test case.
    
    Yields:
        dict: The activities dictionary (for reference during tests).
    """
    # Store the original state
    original_activities = {
        name: {
            "description": activity["description"],
            "schedule": activity["schedule"],
            "max_participants": activity["max_participants"],
            "participants": activity["participants"].copy()
        }
        for name, activity in activities.items()
    }
    
    yield activities
    
    # Restore the original state after the test
    activities.clear()
    activities.update(original_activities)
