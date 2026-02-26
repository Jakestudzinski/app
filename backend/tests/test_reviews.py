"""
Test suite for Customer Reviews feature
Tests: Submit reviews, public reviews, customer reviews, admin reviews management

Endpoints covered:
- POST /api/reviews - Submit review (customer auth required)
- GET /api/reviews - Public reviews (only 3+ star active)
- GET /api/auth/reviews - Customer's own reviews
- GET /api/admin/reviews - All reviews (admin auth)
- PATCH /api/admin/reviews/{id}/toggle - Pause/unpause review
- DELETE /api/admin/reviews/{id} - Delete review
- POST /api/admin/reviews/toggle-display - Global toggle
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_CUSTOMER_EMAIL = "test@test.com"
TEST_CUSTOMER_PASSWORD = "Test1234!"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"


class TestPublicReviewsAPI:
    """Test public reviews endpoint - no auth required"""

    def test_get_public_reviews_returns_reviews(self):
        """GET /api/reviews returns reviews list with metadata"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        
        data = response.json()
        assert "reviews" in data
        assert "averageRating" in data
        assert "totalCount" in data
        assert isinstance(data["reviews"], list)

    def test_public_reviews_only_show_3_plus_stars(self):
        """Public reviews only include ratings >= 3 and active status"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        
        data = response.json()
        for review in data["reviews"]:
            assert review["rating"] >= 3, f"Found review with rating {review['rating']} < 3"
            assert review["status"] == "active"

    def test_public_reviews_exclude_email(self):
        """Public reviews should not expose customer email"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        
        data = response.json()
        for review in data["reviews"]:
            assert "email" not in review, "Email should not be exposed in public reviews"


class TestCustomerReviewSubmission:
    """Test review submission - requires customer auth"""

    @pytest.fixture
    def customer_token(self):
        """Get customer auth token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_CUSTOMER_EMAIL,
            "password": TEST_CUSTOMER_PASSWORD
        })
        if response.status_code != 200:
            pytest.skip("Customer login failed - skipping auth tests")
        return response.json().get("token")

    def test_submit_review_success(self, customer_token):
        """POST /api/reviews creates a review"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        unique_text = f"TEST_review_{uuid.uuid4().hex[:8]} - Great quality research peptides!"
        
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": unique_text
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "id" in data

    def test_submit_review_requires_auth(self):
        """POST /api/reviews without auth should fail"""
        response = requests.post(f"{BASE_URL}/api/reviews", json={
            "rating": 5,
            "text": "Great product!"
        })
        assert response.status_code in [401, 403]

    def test_submit_review_rating_validation(self, customer_token):
        """Rating must be 1-5"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        # Test rating 0
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 0,
            "text": "Test review"
        })
        assert response.status_code == 400

        # Test rating 6
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 6,
            "text": "Test review"
        })
        assert response.status_code == 400

    def test_submit_review_text_required(self, customer_token):
        """Review text is required"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": ""
        })
        assert response.status_code == 400

    def test_get_customer_reviews(self, customer_token):
        """GET /api/auth/reviews returns customer's own reviews"""
        headers = {"Authorization": f"Bearer {customer_token}"}
        
        response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "reviews" in data
        assert isinstance(data["reviews"], list)


class TestAdminReviewsManagement:
    """Test admin review management - requires admin auth"""

    @pytest.fixture
    def admin_token(self):
        """Get admin auth token"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code != 200:
            pytest.skip("Admin login failed - skipping admin tests")
        return response.json().get("token")

    def test_admin_get_all_reviews(self, admin_token):
        """GET /api/admin/reviews returns all reviews with displayEnabled"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "reviews" in data
        assert "displayEnabled" in data
        assert "averageRating" in data
        assert isinstance(data["reviews"], list)

    def test_admin_reviews_include_email(self, admin_token):
        """Admin reviews should include customer email"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        if data["reviews"]:
            review = data["reviews"][0]
            assert "email" in review, "Admin reviews should include email"

    def test_admin_toggle_review_status(self, admin_token):
        """PATCH /api/admin/reviews/{id}/toggle pauses/unpauses review"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Get a review to toggle
        reviews_response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        reviews = reviews_response.json().get("reviews", [])
        
        if not reviews:
            pytest.skip("No reviews available to toggle")
        
        review_id = reviews[0]["id"]
        original_status = reviews[0]["status"]
        
        # Toggle the review
        response = requests.patch(f"{BASE_URL}/api/admin/reviews/{review_id}/toggle", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "status" in data
        expected_status = "paused" if original_status == "active" else "active"
        assert data["status"] == expected_status
        
        # Toggle back to original
        requests.patch(f"{BASE_URL}/api/admin/reviews/{review_id}/toggle", headers=headers)

    def test_admin_toggle_reviews_display(self, admin_token):
        """POST /api/admin/reviews/toggle-display toggles global display"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Get current state
        reviews_response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        current_enabled = reviews_response.json().get("displayEnabled", True)
        
        # Toggle to opposite
        response = requests.post(f"{BASE_URL}/api/admin/reviews/toggle-display", headers=headers, json={
            "enabled": not current_enabled
        })
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["enabled"] == (not current_enabled)
        
        # Toggle back
        requests.post(f"{BASE_URL}/api/admin/reviews/toggle-display", headers=headers, json={
            "enabled": current_enabled
        })

    def test_admin_reviews_require_auth(self):
        """Admin endpoints require authentication"""
        # GET /api/admin/reviews
        response = requests.get(f"{BASE_URL}/api/admin/reviews")
        assert response.status_code in [401, 403]
        
        # PATCH /api/admin/reviews/{id}/toggle
        response = requests.patch(f"{BASE_URL}/api/admin/reviews/test-id/toggle")
        assert response.status_code in [401, 403]
        
        # POST /api/admin/reviews/toggle-display
        response = requests.post(f"{BASE_URL}/api/admin/reviews/toggle-display", json={"enabled": True})
        assert response.status_code in [401, 403]

    def test_admin_toggle_nonexistent_review(self, admin_token):
        """Toggle on nonexistent review returns 404"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.patch(f"{BASE_URL}/api/admin/reviews/nonexistent-id-12345/toggle", headers=headers)
        assert response.status_code == 404

    def test_admin_delete_nonexistent_review(self, admin_token):
        """Delete on nonexistent review returns 404"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.delete(f"{BASE_URL}/api/admin/reviews/nonexistent-id-12345", headers=headers)
        assert response.status_code == 404


class TestReviewDisplayToggle:
    """Test that global display toggle affects public API"""

    @pytest.fixture
    def admin_token(self):
        """Get admin auth token"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code != 200:
            pytest.skip("Admin login failed")
        return response.json().get("token")

    def test_display_toggle_affects_public_reviews(self, admin_token):
        """When displayEnabled=false, public reviews returns empty"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Get current state
        reviews_response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        original_enabled = reviews_response.json().get("displayEnabled", True)
        
        # Disable display
        requests.post(f"{BASE_URL}/api/admin/reviews/toggle-display", headers=headers, json={
            "enabled": False
        })
        
        # Check public API
        public_response = requests.get(f"{BASE_URL}/api/reviews")
        assert public_response.status_code == 200
        public_data = public_response.json()
        assert public_data["reviews"] == []
        assert public_data["averageRating"] == 0
        assert public_data["totalCount"] == 0
        
        # Restore original state
        requests.post(f"{BASE_URL}/api/admin/reviews/toggle-display", headers=headers, json={
            "enabled": original_enabled
        })
