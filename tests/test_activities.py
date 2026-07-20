"""
Comprehensive endpoint tests for the Mergington High School Activities API.

Tests follow the AAA (Arrange-Act-Assert) pattern for clarity and consistency.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint."""
    
    def test_get_activities_returns_all_activities(self, client, reset_activities):
        """
        Test that GET /activities returns all available activities.
        
        AAA Pattern:
        - Arrange: No setup needed; activities are in their default state
        - Act: Make GET request to /activities
        - Assert: Verify response status and contains expected activities
        """
        # Arrange
        expected_activities = [
            "Chess Club", "Programming Class", "Gym Class", 
            "Basketball Team", "Tennis Club", "Debate Club", 
            "Science Club", "Art Studio", "Theater Club"
        ]
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        activities_data = response.json()
        assert isinstance(activities_data, dict)
        for activity_name in expected_activities:
            assert activity_name in activities_data
    
    def test_get_activities_returns_correct_structure(self, client, reset_activities):
        """
        Test that each activity has the required fields.
        
        AAA Pattern:
        - Arrange: Define expected fields
        - Act: Get activities from endpoint
        - Assert: Verify each activity has all required fields
        """
        # Arrange
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        # Act
        response = client.get("/activities")
        activities_data = response.json()
        
        # Assert
        assert response.status_code == 200
        for activity_name, activity_info in activities_data.items():
            assert isinstance(activity_info, dict), f"{activity_name} should be a dict"
            assert required_fields.issubset(activity_info.keys()), \
                f"{activity_name} missing required fields"
            assert isinstance(activity_info["description"], str)
            assert isinstance(activity_info["schedule"], str)
            assert isinstance(activity_info["max_participants"], int)
            assert isinstance(activity_info["participants"], list)


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""
    
    def test_signup_with_valid_activity_and_email(self, client, reset_activities):
        """
        Test successful signup for an existing activity with a new email.
        
        AAA Pattern:
        - Arrange: Prepare valid activity name and new email
        - Act: Post signup request
        - Assert: Verify 200 status, message, and participants list updated
        """
        # Arrange
        activity_name = "Chess Club"
        new_email = "test.student@mergington.edu"
        
        # Get initial participant count
        initial_response = client.get("/activities")
        initial_count = len(initial_response.json()[activity_name]["participants"])
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": new_email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Signed up {new_email} for {activity_name}"
        
        # Verify participant was added
        updated_response = client.get("/activities")
        updated_participants = updated_response.json()[activity_name]["participants"]
        assert new_email in updated_participants
        assert len(updated_participants) == initial_count + 1
    
    def test_signup_duplicate_email_returns_400(self, client, reset_activities):
        """
        Test that signing up the same email twice returns 400 error.
        
        AAA Pattern:
        - Arrange: Get an existing participant email from an activity
        - Act: Try to signup that same email for the same activity
        - Assert: Verify 400 status and appropriate error message
        """
        # Arrange
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"  # Already signed up from initial data
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # Assert
        assert response.status_code == 400
        assert response.json()["detail"] == "Student already signed up for this activity"
    
    def test_signup_nonexistent_activity_returns_404(self, client, reset_activities):
        """
        Test that signing up for a non-existent activity returns 404 error.
        
        AAA Pattern:
        - Arrange: Prepare a non-existent activity name
        - Act: Try to signup for that activity
        - Assert: Verify 404 status and appropriate error message
        """
        # Arrange
        fake_activity = "Basket Weaving Club"
        test_email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{fake_activity}/signup",
            params={"email": test_email}
        )
        
        # Assert
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/participants endpoint."""
    
    def test_unregister_existing_participant_success(self, client, reset_activities):
        """
        Test successful unregistration of an existing participant.
        
        AAA Pattern:
        - Arrange: Get an existing participant from an activity
        - Act: Delete that participant from the activity
        - Assert: Verify 200 status, message, and participants list updated
        """
        # Arrange
        activity_name = "Chess Club"
        participant_email = "michael@mergington.edu"  # Already signed up from initial data
        
        # Get initial participant count
        initial_response = client.get("/activities")
        initial_count = len(initial_response.json()[activity_name]["participants"])
        assert participant_email in initial_response.json()[activity_name]["participants"]
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": participant_email}
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json()["message"] == f"Unregistered {participant_email} from {activity_name}"
        
        # Verify participant was removed
        updated_response = client.get("/activities")
        updated_participants = updated_response.json()[activity_name]["participants"]
        assert participant_email not in updated_participants
        assert len(updated_participants) == initial_count - 1
    
    def test_unregister_non_participant_returns_404(self, client, reset_activities):
        """
        Test that unregistering a non-participant returns 404 error.
        
        AAA Pattern:
        - Arrange: Prepare an email not in the activity's participants
        - Act: Try to unregister that email from the activity
        - Assert: Verify 404 status and appropriate error message
        """
        # Arrange
        activity_name = "Chess Club"
        non_participant_email = "nobody@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": non_participant_email}
        )
        
        # Assert
        assert response.status_code == 404
        assert response.json()["detail"] == "Student is not signed up for this activity"
    
    def test_unregister_from_nonexistent_activity_returns_404(self, client, reset_activities):
        """
        Test that unregistering from a non-existent activity returns 404 error.
        
        AAA Pattern:
        - Arrange: Prepare a non-existent activity name
        - Act: Try to unregister from that activity
        - Assert: Verify 404 status and appropriate error message
        """
        # Arrange
        fake_activity = "Basket Weaving Club"
        test_email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{fake_activity}/participants",
            params={"email": test_email}
        )
        
        # Assert
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"
