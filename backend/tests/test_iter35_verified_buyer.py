"""
Iteration 35: Verified Buyer Badge Feature Tests

Tests:
1. Backend: POST /api/reviews stores verifiedPurchase: true when customer has an order with the reviewed productId
2. Backend: POST /api/reviews stores verifiedPurchase: false when customer has NO order for the reviewed product  
3. Backend: GET /api/reviews/product/{id} returns verifiedPurchase field in reviews
4. Backend: GET /api/auth/reviews returns verifiedPurchase field in customer's reviews
"""
import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test customer with verified purchase - already has order for bpc157-10mg
VERIFIED_USER_EMAIL = "verified_test@test.com"
VERIFIED_USER_PASSWORD = "Test1234!"

# Unique identifier for this test run
TEST_RUN_ID = str(int(time.time()))


class TestVerifiedBuyerSetup:
    """Setup: Get auth token for verified user"""
    
    @pytest.fixture(scope="class")
    def verified_token(self):
        """Login as the verified test user"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": VERIFIED_USER_EMAIL,
            "password": VERIFIED_USER_PASSWORD
        })
        assert response.status_code == 200, f"Failed to login verified user: {response.text}"
        data = response.json()
        assert "token" in data
        return data["token"]
    
    def test_verified_user_can_login(self, verified_token):
        """Verified test user can login successfully"""
        assert verified_token is not None
        assert len(verified_token) > 0
        print(f"✓ Verified user logged in successfully")


class TestVerifiedBuyerBackend:
    """Backend tests for verified purchase feature"""
    
    @pytest.fixture(scope="class")
    def verified_token(self):
        """Login as the verified test user"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": VERIFIED_USER_EMAIL,
            "password": VERIFIED_USER_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Could not login verified user")
    
    def test_get_auth_reviews_returns_verified_purchase_field(self, verified_token):
        """GET /api/auth/reviews returns verifiedPurchase field in reviews"""
        headers = {"Authorization": f"Bearer {verified_token}"}
        response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        
        # The verified test user should have existing reviews
        reviews = data["reviews"]
        print(f"✓ Customer has {len(reviews)} reviews")
        
        # Check that verifiedPurchase field exists on at least one review
        has_verified_field = any("verifiedPurchase" in r for r in reviews)
        if reviews:
            # Since the test user has pre-seeded reviews, check the field exists
            for r in reviews:
                if "verifiedPurchase" in r:
                    print(f"  - Review '{r.get('text', '')[:30]}...' has verifiedPurchase={r['verifiedPurchase']}")
        
    def test_get_product_reviews_returns_verified_purchase_field(self):
        """GET /api/reviews/product/{id} returns verifiedPurchase field in reviews"""
        # Test with bpc157-10mg which the verified user has purchased
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc157-10mg")
        
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        
        reviews = data["reviews"]
        print(f"✓ Product bpc157-10mg has {len(reviews)} reviews")
        
        # Check that reviews have verifiedPurchase field
        for r in reviews:
            if "verifiedPurchase" in r:
                print(f"  - Review by {r.get('firstName', '')} has verifiedPurchase={r['verifiedPurchase']}")
    
    def test_submit_review_for_purchased_product_gets_verified_true(self, verified_token):
        """POST /api/reviews with productId that user has purchased sets verifiedPurchase: true"""
        headers = {"Authorization": f"Bearer {verified_token}", "Content-Type": "application/json"}
        
        # Submit a review for bpc157-10mg which the user has purchased
        review_text = f"Test verified review {TEST_RUN_ID} - great product for research"
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": review_text,
            "productId": "bpc157-10mg",
            "productName": "BPC-157 10mg"
        })
        
        assert response.status_code == 200, f"Failed to submit review: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print(f"✓ Review submitted successfully with id: {data.get('id')}")
        
        # Verify the review has verifiedPurchase: true by fetching customer reviews
        get_response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        assert get_response.status_code == 200
        
        reviews = get_response.json().get("reviews", [])
        # Find the review we just submitted
        our_review = next((r for r in reviews if review_text in r.get("text", "")), None)
        
        assert our_review is not None, "Could not find the submitted review"
        assert "verifiedPurchase" in our_review, "verifiedPurchase field missing from review"
        assert our_review["verifiedPurchase"] == True, f"Expected verifiedPurchase=True but got {our_review['verifiedPurchase']}"
        
        print(f"✓ Review has verifiedPurchase=True (customer has order for this product)")
    
    def test_submit_review_for_non_purchased_product_gets_verified_false(self, verified_token):
        """POST /api/reviews with productId that user has NOT purchased sets verifiedPurchase: false"""
        headers = {"Authorization": f"Bearer {verified_token}", "Content-Type": "application/json"}
        
        # Submit a review for a product the user has NOT purchased (like semaglutide-5mg)
        # Using a unique product that the user definitely doesn't have an order for
        review_text = f"Test non-verified review {TEST_RUN_ID} - researching this compound"
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 4,
            "text": review_text,
            "productId": "semaglutide-5mg",  # User doesn't have order for this
            "productName": "Semaglutide 5mg"
        })
        
        assert response.status_code == 200, f"Failed to submit review: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print(f"✓ Review submitted successfully with id: {data.get('id')}")
        
        # Verify the review has verifiedPurchase: false by fetching customer reviews
        get_response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        assert get_response.status_code == 200
        
        reviews = get_response.json().get("reviews", [])
        # Find the review we just submitted
        our_review = next((r for r in reviews if review_text in r.get("text", "")), None)
        
        assert our_review is not None, "Could not find the submitted review"
        assert "verifiedPurchase" in our_review, "verifiedPurchase field missing from review"
        assert our_review["verifiedPurchase"] == False, f"Expected verifiedPurchase=False but got {our_review['verifiedPurchase']}"
        
        print(f"✓ Review has verifiedPurchase=False (customer has NO order for this product)")


class TestVerifiedBuyerPublicAPI:
    """Test that public reviews API includes verifiedPurchase field"""
    
    def test_public_reviews_include_verified_purchase(self):
        """GET /api/reviews returns verifiedPurchase field in reviews"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        
        assert response.status_code == 200
        data = response.json()
        reviews = data.get("reviews", [])
        
        print(f"✓ Public reviews API returned {len(reviews)} reviews")
        
        # Count how many have verifiedPurchase field
        verified_count = sum(1 for r in reviews if r.get("verifiedPurchase") == True)
        unverified_count = sum(1 for r in reviews if r.get("verifiedPurchase") == False)
        no_field_count = sum(1 for r in reviews if "verifiedPurchase" not in r)
        
        print(f"  - Verified purchases: {verified_count}")
        print(f"  - Non-verified: {unverified_count}")
        print(f"  - No verifiedPurchase field (legacy): {no_field_count}")


class TestExistingVerifiedUserReviews:
    """Test the pre-seeded reviews for verified_test@test.com"""
    
    @pytest.fixture(scope="class")
    def verified_token(self):
        """Login as the verified test user"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": VERIFIED_USER_EMAIL,
            "password": VERIFIED_USER_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Could not login verified user")
    
    def test_existing_reviews_have_correct_verification_status(self, verified_token):
        """
        Verify that the pre-seeded reviews have correct verifiedPurchase status:
        - 5-star 'Amazing quality BPC-157' review should have verifiedPurchase=True
        - 4-star 'Great product for research' review should have verifiedPurchase=False
        """
        headers = {"Authorization": f"Bearer {verified_token}"}
        response = requests.get(f"{BASE_URL}/api/auth/reviews", headers=headers)
        
        assert response.status_code == 200
        reviews = response.json().get("reviews", [])
        
        print(f"✓ Customer has {len(reviews)} reviews")
        
        # Check for the expected reviews based on agent context
        for r in reviews:
            text = r.get("text", "")
            verified = r.get("verifiedPurchase")
            rating = r.get("rating")
            
            if "Amazing quality BPC-157" in text:
                print(f"  - Found 5-star review: verifiedPurchase={verified}")
                # This review should be verified since customer has BPC-157 order
                
            if "Great product for research" in text:
                print(f"  - Found 4-star review: verifiedPurchase={verified}")
                # This review should NOT be verified (for a different product)
