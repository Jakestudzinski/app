"""
Iteration 32 Backend Tests
Tests for newly implemented features:
1. PUT /api/admin/promo-codes/{id} - Edit promo code discount value
2. PATCH /api/admin/reviews/{id}/censor - Censor review text
3. GET /api/reviews/product/{product_id} - Get product-specific reviews
4. POST /api/reviews - Profanity filter rejects vulgar language
5. Partner compensationType and rewardPointsPerPeriod fields in dashboard
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAdminAuth:
    """Admin authentication tests"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin token for authenticated tests"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        return response.json()["token"]
    
    def test_admin_login_works(self):
        """Test admin login returns token"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["success"] == True
        print("✓ Admin login successful")


class TestPromoCodeEdit:
    """Tests for PUT /api/admin/promo-codes/{id} - Edit promo codes"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json()["token"]
    
    def test_create_and_edit_promo_code(self, admin_token):
        """Test creating a promo code and then editing its discount value"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Create a test promo code
        test_code = f"TESTEDIT{uuid.uuid4().hex[:4].upper()}"
        create_response = requests.post(f"{BASE_URL}/api/admin/promo-codes", headers=headers, json={
            "code": test_code,
            "discountType": "percentage",
            "discountValue": 10,
            "minOrder": 50,
            "maxUses": 100
        })
        assert create_response.status_code == 200, f"Create failed: {create_response.text}"
        promo_id = create_response.json()["id"]
        print(f"✓ Created promo code {test_code} with id {promo_id}")
        
        # Edit the promo code discount value using PUT
        edit_response = requests.put(f"{BASE_URL}/api/admin/promo-codes/{promo_id}", headers=headers, json={
            "discountValue": 25,
            "discountType": "percentage",
            "minOrder": 100,
            "maxUses": 50
        })
        assert edit_response.status_code == 200, f"Edit failed: {edit_response.text}"
        assert edit_response.json()["success"] == True
        print(f"✓ Edited promo code discount from 10% to 25%")
        
        # Verify the edit by fetching promo codes
        list_response = requests.get(f"{BASE_URL}/api/admin/promo-codes", headers=headers)
        assert list_response.status_code == 200
        codes = list_response.json()["codes"]
        edited_code = next((c for c in codes if c["id"] == promo_id), None)
        assert edited_code is not None, "Edited code not found"
        assert edited_code["discountValue"] == 25, f"Expected 25, got {edited_code['discountValue']}"
        assert edited_code["minOrder"] == 100
        print(f"✓ Verified promo code edit: discount={edited_code['discountValue']}%, minOrder=${edited_code['minOrder']}")
        
        # Cleanup - delete the test code
        requests.delete(f"{BASE_URL}/api/admin/promo-codes/{promo_id}", headers=headers)


class TestReviewCensor:
    """Tests for PATCH /api/admin/reviews/{id}/censor - Censor review text"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json()["token"]
    
    @pytest.fixture(scope="class")
    def customer_token(self):
        """Register or login a test customer"""
        # Try to register, if exists login
        test_email = f"censortestuser@test.com"
        register_response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "TestPass123",
            "firstName": "Censor",
            "lastName": "Tester"
        })
        if register_response.status_code == 200:
            return register_response.json()["token"]
        # Try login
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": test_email,
            "password": "TestPass123"
        })
        if login_response.status_code == 200:
            return login_response.json()["token"]
        pytest.skip("Could not authenticate customer for censor test")
    
    def test_censor_review(self, admin_token, customer_token):
        """Test censoring a review with admin endpoint"""
        admin_headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        customer_headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        # Create a review to censor
        review_text = "This is a clean review for testing censor functionality"
        create_response = requests.post(f"{BASE_URL}/api/reviews", headers=customer_headers, json={
            "rating": 5,
            "text": review_text,
            "productName": "BPC-157",
            "productId": "bpc-157"
        })
        assert create_response.status_code == 200, f"Review creation failed: {create_response.text}"
        review_id = create_response.json()["id"]
        print(f"✓ Created test review with id {review_id}")
        
        # Censor the review
        censor_text = "[Review removed for testing purposes]"
        censor_response = requests.patch(f"{BASE_URL}/api/admin/reviews/{review_id}/censor", headers=admin_headers, json={
            "text": censor_text
        })
        assert censor_response.status_code == 200, f"Censor failed: {censor_response.text}"
        assert censor_response.json()["success"] == True
        print(f"✓ Censored review successfully")
        
        # Verify censor was applied
        list_response = requests.get(f"{BASE_URL}/api/admin/reviews", headers=admin_headers)
        assert list_response.status_code == 200
        reviews = list_response.json()["reviews"]
        censored_review = next((r for r in reviews if r["id"] == review_id), None)
        assert censored_review is not None, "Censored review not found"
        assert censored_review["text"] == censor_text, f"Expected '{censor_text}', got '{censored_review['text']}'"
        assert censored_review.get("censored") == True
        print(f"✓ Verified review text censored: '{censored_review['text']}'")


class TestProductReviews:
    """Tests for GET /api/reviews/product/{product_id}"""
    
    def test_get_product_reviews_endpoint(self):
        """Test getting reviews for a specific product"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/bpc-157")
        assert response.status_code == 200, f"Failed: {response.text}"
        data = response.json()
        assert "reviews" in data
        assert "averageRating" in data
        assert "totalCount" in data
        print(f"✓ GET /api/reviews/product/bpc-157 returned {data['totalCount']} reviews, avg rating: {data['averageRating']}")
    
    def test_get_nonexistent_product_reviews(self):
        """Test getting reviews for a product with no reviews returns empty"""
        response = requests.get(f"{BASE_URL}/api/reviews/product/nonexistent-product-xyz")
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        assert isinstance(data["reviews"], list)
        print(f"✓ Non-existent product returns empty reviews list")


class TestProfanityFilter:
    """Tests for POST /api/reviews profanity rejection"""
    
    @pytest.fixture(scope="class")
    def customer_token(self):
        """Register or login a test customer"""
        test_email = f"profanitytest{uuid.uuid4().hex[:4]}@test.com"
        register_response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "TestPass123",
            "firstName": "Profanity",
            "lastName": "Tester"
        })
        if register_response.status_code == 200:
            return register_response.json()["token"]
        pytest.skip("Could not register customer for profanity test")
    
    def test_review_rejects_vulgar_language(self, customer_token):
        """Test that reviews with vulgar words are rejected"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        # Test with vulgar word 'fuck'
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 1,
            "text": "This product is fucking terrible",
            "productName": "Test Product",
            "productId": "test-product"
        })
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        assert "inappropriate" in response.json().get("detail", "").lower()
        print(f"✓ Review with 'fuck' rejected with 400: {response.json()['detail']}")
    
    def test_review_accepts_clean_text(self, customer_token):
        """Test that clean reviews are accepted"""
        headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        response = requests.post(f"{BASE_URL}/api/reviews", headers=headers, json={
            "rating": 5,
            "text": "This product is amazing and works great!",
            "productName": "BPC-157",
            "productId": "bpc-157"
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        assert response.json()["success"] == True
        print(f"✓ Clean review accepted successfully")


class TestPartnerCompensationType:
    """Tests for partner compensationType and rewardPointsPerPeriod fields"""
    
    def test_partner_login_returns_compensation_fields(self):
        """Test partner login and dashboard includes compensation type"""
        # Login as test partner
        login_response = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": "testinfluencer",
            "password": "Partner123"
        })
        assert login_response.status_code == 200, f"Partner login failed: {login_response.text}"
        token = login_response.json()["token"]
        print(f"✓ Partner login successful")
        
        # Get dashboard
        headers = {"Authorization": f"Bearer {token}"}
        dashboard_response = requests.get(f"{BASE_URL}/api/partners/dashboard", headers=headers)
        assert dashboard_response.status_code == 200, f"Dashboard failed: {dashboard_response.text}"
        
        data = dashboard_response.json()
        partner = data.get("partner", {})
        
        # Check compensation type field exists
        assert "compensationType" in partner, "compensationType field missing"
        assert partner["compensationType"] in ["revenue_share", "reward_points"], f"Invalid compensationType: {partner['compensationType']}"
        
        # Check rewardPointsPerPeriod field exists
        assert "rewardPointsPerPeriod" in partner, "rewardPointsPerPeriod field missing"
        
        print(f"✓ Partner dashboard returns compensationType: {partner['compensationType']}")
        print(f"✓ Partner dashboard returns rewardPointsPerPeriod: {partner['rewardPointsPerPeriod']}")


class TestRegressionAPIs:
    """Basic regression tests for core APIs"""
    
    def test_root_api_accessible(self):
        """Test root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        print("✓ Root API accessible")
    
    def test_public_reviews_endpoint(self):
        """Test public reviews endpoint"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        assert "averageRating" in data
        print(f"✓ Public reviews: {len(data['reviews'])} reviews, avg: {data['averageRating']}")
    
    def test_shop_products_load(self):
        """Test products endpoints"""
        response = requests.get(f"{BASE_URL}/api/products/custom")
        assert response.status_code == 200
        print("✓ Custom products endpoint accessible")
    
    def test_loyalty_tiers_endpoint(self):
        """Test loyalty tiers endpoint"""
        response = requests.get(f"{BASE_URL}/api/loyalty/tiers")
        assert response.status_code == 200
        data = response.json()
        assert "tiers" in data
        print(f"✓ Loyalty tiers: {len(data['tiers'])} tiers")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
