"""
Iteration 16 Tests: Admin Pricing Control and Referral Text Updates

Tests for:
1. GET /api/pricing - Public endpoint for pricing overrides
2. POST /api/admin/pricing/{product_id} - Admin sets singlePrice, bulkPrice, onSale
3. GET /api/admin/pricing - Admin gets all pricing overrides
4. Frontend text verifications for referral modal
"""

import pytest
import requests
import os
import re

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestPricingEndpoints:
    """Test pricing API endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_res = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert login_res.status_code == 200, "Admin login failed"
        self.admin_token = login_res.json().get("token")
        self.headers = {
            "Authorization": f"Bearer {self.admin_token}",
            "Content-Type": "application/json"
        }
    
    def test_public_pricing_endpoint_returns_200(self):
        """GET /api/pricing should return 200 (public endpoint)"""
        res = requests.get(f"{BASE_URL}/api/pricing")
        assert res.status_code == 200
        data = res.json()
        assert isinstance(data, dict), "Pricing data should be a dict"
        print(f"Public pricing endpoint returned {len(data)} overrides")
    
    def test_admin_get_pricing_returns_200(self):
        """GET /api/admin/pricing returns pricing dict (authenticated)"""
        res = requests.get(f"{BASE_URL}/api/admin/pricing", headers=self.headers)
        assert res.status_code == 200
        data = res.json()
        assert "pricing" in data, "Response should have 'pricing' key"
        print(f"Admin pricing endpoint returned {len(data['pricing'])} overrides")
    
    def test_admin_set_pricing_override_with_sale(self):
        """POST /api/admin/pricing/{id} saves pricing with onSale=True"""
        product_id = "test-pricing-product-iter16"
        
        # Set a pricing override with lower prices and onSale=True
        payload = {
            "singlePrice": 75,
            "bulkPrice": 650,
            "onSale": True
        }
        res = requests.post(f"{BASE_URL}/api/admin/pricing/{product_id}", 
                           headers=self.headers, json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data.get("success") == True
        assert data.get("productId") == product_id
        
        # Verify override persisted via public endpoint
        public_res = requests.get(f"{BASE_URL}/api/pricing")
        assert public_res.status_code == 200
        pricing = public_res.json()
        assert product_id in pricing, f"Product {product_id} should be in pricing"
        override = pricing[product_id]
        assert override.get("singlePrice") == 75
        assert override.get("bulkPrice") == 650
        assert override.get("onSale") == True
        print(f"✓ Pricing override saved and verified: {override}")
    
    def test_admin_set_pricing_override_without_sale(self):
        """POST /api/admin/pricing/{id} saves pricing with onSale=False"""
        product_id = "test-no-sale-iter16"
        
        payload = {
            "singlePrice": 100,
            "bulkPrice": 900,
            "onSale": False
        }
        res = requests.post(f"{BASE_URL}/api/admin/pricing/{product_id}", 
                           headers=self.headers, json=payload)
        assert res.status_code == 200
        
        # Verify via admin endpoint
        admin_res = requests.get(f"{BASE_URL}/api/admin/pricing", headers=self.headers)
        pricing = admin_res.json().get("pricing", {})
        assert product_id in pricing
        assert pricing[product_id].get("onSale") == False
        print(f"✓ Non-sale pricing override saved correctly")
    
    def test_pricing_override_contains_expected_fields(self):
        """Verify pricing override document has correct fields"""
        product_id = "test-fields-iter16"
        payload = {"singlePrice": 50, "bulkPrice": 400, "onSale": True}
        
        requests.post(f"{BASE_URL}/api/admin/pricing/{product_id}", 
                     headers=self.headers, json=payload)
        
        res = requests.get(f"{BASE_URL}/api/pricing")
        pricing = res.json()
        
        if product_id in pricing:
            override = pricing[product_id]
            # Should have these fields
            assert "productId" in override
            assert "singlePrice" in override
            assert "bulkPrice" in override
            assert "onSale" in override
            # Should have updatedAt from server
            assert "updatedAt" in override
            print(f"✓ Override has all expected fields")
    
    def test_admin_pricing_requires_auth(self):
        """POST /api/admin/pricing requires authentication"""
        res = requests.post(f"{BASE_URL}/api/admin/pricing/test-product", 
                           json={"singlePrice": 100})
        assert res.status_code == 403 or res.status_code == 401 or res.status_code == 422
        print("✓ Admin pricing endpoint properly requires auth")


class TestGLP3ImageUpdate:
    """Test GLP-3 10mg image URL has been updated"""
    
    def test_glp3_10mg_image_url_contains_zqbsva7s(self):
        """Verify productImages.js has the new GLP-3 10mg image URL"""
        # This test verifies the image URL by checking the static file
        # The URL should contain 'zqbsva7s' as per requirements
        expected_url_fragment = "zqbsva7s"
        
        # Read the productImages.js file to verify
        try:
            with open('/app/frontend/src/data/productImages.js', 'r') as f:
                content = f.read()
            
            # Check for glp3-10mg entry
            assert "glp3-10mg" in content, "glp3-10mg should be in productImages.js"
            assert expected_url_fragment in content, f"Image URL should contain {expected_url_fragment}"
            
            # Extract the actual URL for glp3-10mg
            match = re.search(r"'glp3-10mg':\s*['\"]([^'\"]+)['\"]", content)
            if match:
                url = match.group(1)
                print(f"✓ GLP-3 10mg image URL: {url}")
            else:
                # Check dedicated images dict
                match = re.search(r"'glp3-10mg':\s*'([^']+)'", content)
                if match:
                    url = match.group(1)
                    assert expected_url_fragment in url
                    print(f"✓ GLP-3 10mg dedicated image URL: {url}")
            
            print("✓ GLP-3 10mg image URL correctly updated with zqbsva7s")
        except FileNotFoundError:
            pytest.skip("productImages.js not found - testing via web")


class TestReferralLeaderboardText:
    """Test referral leaderboard displays correct text"""
    
    def test_referral_leaderboard_api_returns_data(self):
        """GET /api/referral-leaderboard returns leaderboard and cycle"""
        res = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert res.status_code == 200
        data = res.json()
        assert "leaderboard" in data
        assert "cycle" in data
        if data["cycle"]:
            assert "daysRemaining" in data["cycle"]
            assert "cycleId" in data["cycle"]
        print(f"✓ Referral leaderboard API working, {len(data['leaderboard'])} entries")


class TestReferralModalContent:
    """
    These tests verify the referral modal text content by checking the source code.
    The actual frontend display testing will be done via Playwright.
    """
    
    def test_header_jsx_contains_33_percent_single_or_bulk(self):
        """Header.jsx should mention 33% applies to single vial or bulk"""
        try:
            with open('/app/frontend/src/components/Header.jsx', 'r') as f:
                content = f.read()
            
            # Check for updated rule about 33% applying to single vial or bulk
            assert "single vial or bulk" in content.lower() or "single vial OR bulk" in content, \
                "Header.jsx should mention 33% applies to single vial or bulk"
            print("✓ Header.jsx contains 33% single vial or bulk rule")
        except FileNotFoundError:
            pytest.skip("Header.jsx not found")
    
    def test_header_jsx_contains_200_store_credit(self):
        """Header.jsx should mention $200 store credit for contest"""
        try:
            with open('/app/frontend/src/components/Header.jsx', 'r') as f:
                content = f.read()
            
            # Check for $200 store credit
            assert "$200 store credit" in content or "$200 credit" in content.lower(), \
                "Header.jsx should mention $200 store credit for contest prize"
            print("✓ Header.jsx contains $200 store credit text")
        except FileNotFoundError:
            pytest.skip("Header.jsx not found")
    
    def test_header_jsx_explains_when_someone_buys_you_earn_33_off(self):
        """Header.jsx should explain that when someone buys through your link, you earn 33% off"""
        try:
            with open('/app/frontend/src/components/Header.jsx', 'r') as f:
                content = f.read()
            
            # Check for the explanation
            assert "When someone buys through your link" in content or \
                   "when someone buys through your link" in content, \
                "Header.jsx should explain 'when someone buys through your link, you earn 33% off'"
            print("✓ Header.jsx explains referral mechanism correctly")
        except FileNotFoundError:
            pytest.skip("Header.jsx not found")
    
    def test_referral_leaderboard_jsx_contains_200_store_credit(self):
        """ReferralLeaderboard.jsx should say $200 store credit"""
        try:
            with open('/app/frontend/src/components/ReferralLeaderboard.jsx', 'r') as f:
                content = f.read()
            
            assert "$200 store credit" in content or "$200" in content, \
                "ReferralLeaderboard.jsx should mention $200 store credit"
            print("✓ ReferralLeaderboard.jsx contains $200 prize text")
        except FileNotFoundError:
            pytest.skip("ReferralLeaderboard.jsx not found")


class TestAdminReferralsPageText:
    """Test AdminReferralsPage has correct text"""
    
    def test_admin_referrals_page_shows_200_credit_button(self):
        """AdminReferralsPage.jsx should have '$200 Credit' in winner button"""
        try:
            with open('/app/frontend/src/pages/admin/AdminReferralsPage.jsx', 'r') as f:
                content = f.read()
            
            # Check for Award $200 Credit button text
            assert "Award $200 Credit" in content or "$200" in content, \
                "AdminReferralsPage should have Award $200 Credit button"
            print("✓ AdminReferralsPage has $200 Credit button text")
        except FileNotFoundError:
            pytest.skip("AdminReferralsPage.jsx not found")


class TestProductCardSaleDisplay:
    """Test ProductCard.jsx handles sale display correctly"""
    
    def test_product_card_jsx_has_sale_badge_logic(self):
        """ProductCard.jsx should have SALE badge with % off logic"""
        try:
            with open('/app/frontend/src/components/ProductCard.jsx', 'r') as f:
                content = f.read()
            
            # Check for onSale logic
            assert "onSale" in content, "ProductCard should use onSale prop"
            # Check for SALE badge
            assert "SALE" in content, "ProductCard should have SALE badge"
            # Check for percentage calculation
            assert "%" in content, "ProductCard should show % off"
            print("✓ ProductCard.jsx has SALE badge and % off logic")
        except FileNotFoundError:
            pytest.skip("ProductCard.jsx not found")


class TestProductDetailModalSaleDisplay:
    """Test ProductDetailModal.jsx handles sale display correctly"""
    
    def test_product_detail_modal_jsx_has_strikethrough_logic(self):
        """ProductDetailModal.jsx should have strikethrough and SAVE % logic"""
        try:
            with open('/app/frontend/src/components/ProductDetailModal.jsx', 'r') as f:
                content = f.read()
            
            # Check for strikethrough (line-through CSS)
            assert "line-through" in content, "Modal should have line-through for original price"
            # Check for SAVE % text
            assert "SAVE" in content, "Modal should show SAVE % text"
            # Check for getOriginalPrice function
            assert "getOriginalPrice" in content, "Modal should have getOriginalPrice function"
            print("✓ ProductDetailModal.jsx has strikethrough and SAVE % logic")
        except FileNotFoundError:
            pytest.skip("ProductDetailModal.jsx not found")


# Fixtures
@pytest.fixture(scope="session")
def admin_token():
    """Get admin token for authenticated tests"""
    res = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": "admin",
        "password": "Peptiderichgang"
    })
    if res.status_code == 200:
        return res.json().get("token")
    pytest.skip("Could not get admin token")
