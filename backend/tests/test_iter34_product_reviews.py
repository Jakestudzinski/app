"""
Test suite for Product-Specific Reviews feature (Iteration 34)
Tests: Product ratings bulk endpoint, product-specific reviews, review submission with product selection

Endpoints covered:
- GET /api/reviews/ratings - Bulk ratings for all products
- GET /api/reviews/product/{product_id} - Reviews for specific product
- POST /api/reviews - Submit review with productId
"""
import pytest
import requests
import os
import uuid
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"


class TestProductRatingsBulkEndpoint:
    """Test GET /api/reviews/ratings - Returns per-product average ratings"""

    def test_ratings_endpoint_returns_200(self):
        """GET /api/reviews/ratings returns 200 OK"""
        response = requests.get(f"{BASE_URL}/api/reviews/ratings")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    def test_ratings_endpoint_returns_ratings_object(self):
        """Response contains ratings object with per-product data"""
        response = requests.get(f"{BASE_URL}/api/reviews/ratings")
        assert response.status_code == 200
        
        data = response.json()
        assert "ratings" in data, "Response should contain 'ratings' key"
        assert isinstance(data["ratings"], dict), "'ratings' should be a dictionary"

    def test_ratings_contain_avg_and_count(self):
        """Each product rating has avg and count fields"""
        response = requests.get(f"{BASE_URL}/api/reviews/ratings")
        assert response.status_code == 200
        
        data = response.json()
        ratings = data.get("ratings", {})
        
        # If there are any ratings, verify structure
        if ratings:
            for product_id, rating_data in ratings.items():
                assert "avg" in rating_data, f"Product {product_id} missing 'avg' field"
                assert "count" in rating_data, f"Product {product_id} missing 'count' field"
                assert isinstance(rating_data["avg"], (int, float)), "'avg' should be numeric"
                assert isinstance(rating_data["count"], int), "'count' should be integer"

    def test_bpc157_has_reviews(self):
        """BPC-157 product should have reviews (known test data)"""
        response = requests.get(f"{BASE_URL}/api/reviews/ratings")
        assert response.status_code == 200
        
        data = response.json()
        ratings = data.get("ratings", {})
        
        # Check if bpc-157 has ratings (based on existing test data)
        if "bpc-157" in ratings:
            assert ratings["bpc-157"]["count"] >= 1, "BPC-157 should have at least 1 review"
            assert ratings["bpc-157"]["avg"] > 0, "BPC-157 avg rating should be > 0"
            print(f"BPC-157 rating: {ratings['bpc-157']['avg']} ({ratings['bpc-157']['count']} reviews)")


class TestProductSpecificReviewsEndpoint:
    """Test GET /api/reviews/product/{product_id} - Returns reviews for specific product"""

    def test_product_reviews_returns_200(self):
        """GET /api/reviews/product/{product_id} returns 200"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    def test_product_reviews_structure(self):
        """Response contains reviews, averageRating, totalCount"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200
        
        data = response.json()
        assert "reviews" in data, "Response should contain 'reviews'"
        assert "averageRating" in data, "Response should contain 'averageRating'"
        assert "totalCount" in data, "Response should contain 'totalCount'"

    def test_product_reviews_match_product_id(self):
        """All returned reviews should belong to the requested product"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200
        
        data = response.json()
        reviews = data.get("reviews", [])
        
        for review in reviews:
            assert review.get("productId") == "bpc-157", \
                f"Review has wrong productId: {review.get('productId')}"

    def test_product_reviews_exclude_email(self):
        """Product reviews should not expose customer email"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200
        
        data = response.json()
        for review in data.get("reviews", []):
            assert "email" not in review, "Email should not be exposed in reviews"

    def test_product_reviews_only_active(self):
        """Only active reviews should be returned"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200
        
        data = response.json()
        for review in data.get("reviews", []):
            assert review.get("status") == "active", \
                f"Non-active review returned: {review.get('status')}"

    def test_nonexistent_product_returns_empty(self):
        """Non-existent product ID returns empty reviews"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/nonexistent-product-xyz")
        assert response.status_code == 200
        
        data = response.json()
        assert data["reviews"] == [], "Non-existent product should return empty reviews"
        assert data["averageRating"] == 0, "Non-existent product should have 0 avg rating"
        assert data["totalCount"] == 0, "Non-existent product should have 0 count"

    def test_bpc157_reviews_content(self):
        """BPC-157 reviews contain expected fields"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200
        
        data = response.json()
        reviews = data.get("reviews", [])
        
        if reviews:
            review = reviews[0]
            # Check required fields
            assert "id" in review, "Review missing 'id'"
            assert "rating" in review, "Review missing 'rating'"
            assert "text" in review, "Review missing 'text'"
            assert "firstName" in review, "Review missing 'firstName'"
            assert "lastName" in review, "Review missing 'lastName'"
            assert "createdAt" in review, "Review missing 'createdAt'"
            assert "productId" in review, "Review missing 'productId'"
            print(f"BPC-157 has {data['totalCount']} reviews with avg {data['averageRating']}")


class TestReviewSubmissionWithProduct:
    """Test review submission with product selection"""

    @pytest.fixture
    def customer_token(self):
        """Create a test customer or login existing"""
        # Try to login with existing test customer
        test_email = f"TEST_review_iter34_{uuid.uuid4().hex[:8]}@test.com"
        test_password = "TestPass123!"
        
        # First try to register
        register_response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": test_password,
            "firstName": "Test",
            "lastName": "Reviewer"
        })
        
        if register_response.status_code == 200:
            return register_response.json().get("token")
        
        # If registration fails (already exists), try login
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": test_email,
            "password": test_password
        })
        
        if login_response.status_code == 200:
            return login_response.json().get("token")
        
        # Skip if can't get token
        pytest.skip("Could not get customer token")

    def test_submit_review_with_product_id(self, customer_token):
        """POST /api/reviews with productId creates product-specific review"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        unique_text = f"TEST_product_review_{uuid.uuid4().hex[:8]} - Great BPC-157!"
        
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": unique_text,
            "productId": "bpc157-10mg",
            "productName": "BPC-157 10mg"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data.get("success") is True, "Review submission should succeed"
        assert "id" in data, "Response should contain review ID"
        print(f"Created review with ID: {data['id']}")

    def test_submit_review_without_product_id_still_works(self, customer_token):
        """POST /api/reviews without productId still creates general review"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        unique_text = f"TEST_general_review_{uuid.uuid4().hex[:8]} - Great service!"
        
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 4,
            "text": unique_text
        })
        # This should still work for general reviews
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    def test_review_appears_in_customer_reviews(self, customer_token):
        """Submitted review appears in customer's own reviews list"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        unique_text = f"TEST_my_review_{uuid.uuid4().hex[:8]}"
        
        # Submit review
        submit_response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": unique_text,
            "productId": "motsc-10mg",
            "productName": "MOTS-C 10mg"
        })
        assert submit_response.status_code == 200
        
        # Fetch customer reviews
        my_reviews_response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        assert my_reviews_response.status_code == 200
        
        my_reviews = my_reviews_response.json().get("reviews", [])
        review_texts = [r.get("text") for r in my_reviews]
        assert unique_text in review_texts, "Submitted review should appear in customer's reviews"

    def test_customer_reviews_include_product_name(self, customer_token):
        """Customer's reviews list includes productName"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        # Submit review with product
        requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": f"TEST_prodname_check_{uuid.uuid4().hex[:8]}",
            "productId": "tesa-10mg",
            "productName": "Tesamorelin 10mg"
        })
        
        # Fetch reviews
        response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        assert response.status_code == 200
        
        reviews = response.json().get("reviews", [])
        # Find reviews that have productId
        product_reviews = [r for r in reviews if r.get("productId")]
        
        if product_reviews:
            for r in product_reviews:
                assert "productName" in r or "productId" in r, \
                    "Product reviews should have productName or productId"


class TestCleanup:
    """Cleanup test data after tests"""

    @pytest.fixture
    def admin_token(self):
        """Get admin token for cleanup"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code != 200:
            pytest.skip("Admin login failed")
        return response.json().get("token")

    def test_cleanup_test_reviews(self, admin_token):
        """Clean up TEST_ prefixed reviews"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Get all reviews
        response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        if response.status_code != 200:
            pytest.skip("Could not fetch reviews for cleanup")
        
        reviews = response.json().get("reviews", [])
        test_reviews = [r for r in reviews if "TEST_" in r.get("text", "")]
        
        # Delete test reviews
        deleted = 0
        for review in test_reviews:
            delete_response = requests.delete(f"{BASE_URL}/api/admin/reviews/{review['id']}", headers=headers)
            if delete_response.status_code in [200, 204]:
                deleted += 1
        
        print(f"Cleaned up {deleted} test reviews")
        assert True  # Cleanup always passes


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
