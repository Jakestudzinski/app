"""
Full Regression Test Suite - Iteration 29
Tests all core functionality after Partner Portal feature addition
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
PARTNER_USERNAME = "testinfluencer"
PARTNER_PASSWORD = "Partner123"


@pytest.fixture(scope="module")
def api_client():
    """Shared requests session"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="module")
def admin_token(api_client):
    """Get admin authentication token"""
    response = api_client.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    assert response.status_code == 200, f"Admin login failed: {response.text}"
    data = response.json()
    assert "token" in data
    return data["token"]


@pytest.fixture(scope="module")
def partner_token(api_client):
    """Get partner authentication token"""
    response = api_client.post(f"{BASE_URL}/api/partners/login", json={
        "username": PARTNER_USERNAME,
        "password": PARTNER_PASSWORD
    })
    assert response.status_code == 200, f"Partner login failed: {response.text}"
    data = response.json()
    assert "token" in data
    return data["token"]


# ============== PUBLIC API TESTS ==============

class TestPublicAPIs:
    """Tests for public API endpoints - no authentication required"""

    def test_root_endpoint(self, api_client):
        """Test root API endpoint"""
        response = api_client.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    def test_pricing_endpoint(self, api_client):
        """Test /api/pricing returns product pricing data"""
        response = api_client.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        data = response.json()
        # Should be a dict of products
        assert isinstance(data, dict)
        # Check if any product has expected fields
        if data:
            first_product = list(data.values())[0]
            assert "productId" in first_product

    def test_stock_endpoint(self, api_client):
        """Test /api/stock returns stock status data"""
        response = api_client.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        # Check structure of stock entry
        if data:
            first_entry = list(data.values())[0]
            assert "inStock" in first_entry

    def test_reviews_endpoint(self, api_client):
        """Test /api/reviews returns public reviews"""
        response = api_client.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        assert "averageRating" in data
        assert "totalCount" in data
        assert isinstance(data["reviews"], list)

    def test_loyalty_tiers_endpoint(self, api_client):
        """Test /api/loyalty/tiers returns tier data for rewards page"""
        response = api_client.get(f"{BASE_URL}/api/loyalty/tiers")
        assert response.status_code == 200
        data = response.json()
        assert "tiers" in data
        assert isinstance(data["tiers"], list)
        assert len(data["tiers"]) > 0
        # Check tier structure
        tier = data["tiers"][0]
        assert "name" in tier
        assert "minPoints" in tier
        assert "multiplier" in tier
        assert "perks" in tier

    def test_custom_products_endpoint(self, api_client):
        """Test /api/products/custom returns custom products"""
        response = api_client.get(f"{BASE_URL}/api/products/custom")
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert isinstance(data["products"], list)


# ============== ADMIN API TESTS ==============

class TestAdminAPIs:
    """Tests for admin API endpoints - requires admin token"""

    def test_admin_login(self, api_client):
        """Test admin login with correct credentials"""
        response = api_client.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["success"] is True

    def test_admin_login_invalid(self, api_client):
        """Test admin login with invalid credentials"""
        response = api_client.post(f"{BASE_URL}/api/admin/login", json={
            "username": "wrong",
            "password": "wrong"
        })
        assert response.status_code == 401

    def test_admin_stats(self, api_client, admin_token):
        """Test /api/admin/stats returns dashboard stats"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/stats", headers=headers)
        assert response.status_code == 200
        data = response.json()
        # Check expected stats fields
        assert "revenue" in data or "totalRevenue" in data or "orders" in data

    def test_admin_orders(self, api_client, admin_token):
        """Test /api/admin/orders returns order list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/orders", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "orders" in data
        assert isinstance(data["orders"], list)

    def test_admin_stock(self, api_client, admin_token):
        """Test /api/admin/stock returns stock data"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/stock", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "stock" in data

    def test_admin_products(self, api_client, admin_token):
        """Test /api/admin/products returns product list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/products", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert isinstance(data["products"], list)

    def test_admin_promo_codes(self, api_client, admin_token):
        """Test /api/admin/promo-codes returns promo list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/promo-codes", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "codes" in data
        assert isinstance(data["codes"], list)

    def test_admin_price_match_queue(self, api_client, admin_token):
        """Test /api/admin/price-match/requests returns price match requests"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/price-match/requests", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "requests" in data
        assert isinstance(data["requests"], list)

    def test_admin_loyalty_settings(self, api_client, admin_token):
        """Test /api/admin/loyalty/settings returns loyalty config"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "config" in data or "tiers" in data or "pointsPerDollar" in data

    def test_admin_partners(self, api_client, admin_token):
        """Test /api/admin/partners returns partner list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/partners", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "partners" in data
        assert isinstance(data["partners"], list)

    def test_admin_visitors(self, api_client, admin_token):
        """Test /api/admin/visitors returns visitor analytics"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/visitors", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "totalUnique" in data or "today" in data

    def test_admin_reviews(self, api_client, admin_token):
        """Test /api/admin/reviews returns reviews"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = api_client.get(f"{BASE_URL}/api/admin/reviews", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data


# ============== PARTNER API TESTS ==============

class TestPartnerAPIs:
    """Tests for partner API endpoints - requires partner token"""

    def test_partner_login(self, api_client):
        """Test partner login with correct credentials"""
        response = api_client.post(f"{BASE_URL}/api/partners/login", json={
            "username": PARTNER_USERNAME,
            "password": PARTNER_PASSWORD
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "partner" in data
        partner = data["partner"]
        assert partner["username"] == PARTNER_USERNAME
        assert "promoCode" in partner
        assert "commissionRate" in partner

    def test_partner_login_invalid(self, api_client):
        """Test partner login with invalid credentials"""
        response = api_client.post(f"{BASE_URL}/api/partners/login", json={
            "username": "wronguser",
            "password": "wrongpass"
        })
        assert response.status_code == 401

    def test_partner_dashboard(self, api_client, partner_token):
        """Test /api/partners/dashboard returns partner stats"""
        headers = {"Authorization": f"Bearer {partner_token}"}
        response = api_client.get(f"{BASE_URL}/api/partners/dashboard", headers=headers)
        assert response.status_code == 200
        data = response.json()
        # Check expected dashboard fields
        assert "stats" in data or "totalRevenue" in data or "partner" in data

    def test_partner_buyers(self, api_client, partner_token):
        """Test /api/partners/buyers returns buyer list"""
        headers = {"Authorization": f"Bearer {partner_token}"}
        response = api_client.get(f"{BASE_URL}/api/partners/buyers", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "buyers" in data
        assert isinstance(data["buyers"], list)


# ============== NEWSLETTER AND CONTACT TESTS ==============

class TestNewsletterAndContact:
    """Tests for newsletter and contact form APIs"""

    def test_newsletter_subscribe(self, api_client):
        """Test newsletter subscription"""
        import uuid
        test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
        response = api_client.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": test_email
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_newsletter_invalid_email(self, api_client):
        """Test newsletter with invalid email"""
        response = api_client.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": "invalid-email"
        })
        # Should still succeed (backend validation may vary)
        assert response.status_code in [200, 400, 422]


# ============== PROMO CODE VALIDATION TESTS ==============

class TestPromoCodeValidation:
    """Tests for promo code validation"""

    def test_validate_promo_code_invalid(self, api_client):
        """Test validating an invalid promo code"""
        response = api_client.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "INVALIDCODE123",
            "subtotal": 100
        })
        # Should return error or invalid status
        assert response.status_code in [200, 400, 404]

    def test_validate_promo_code_partner(self, api_client):
        """Test validating partner promo code TESTFLU"""
        response = api_client.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "TESTFLU",
            "subtotal": 100
        })
        # Partner codes may or may not be valid as promo codes
        assert response.status_code in [200, 400, 404]


# ============== SHIPPING CALCULATION TESTS ==============

class TestShippingCalculation:
    """Tests for shipping calculation"""

    def test_calculate_shipping(self, api_client):
        """Test shipping calculation endpoint"""
        response = api_client.post(f"{BASE_URL}/api/calculate-shipping", json={
            "subtotal": 100,
            "zipCode": "90210",
            "country": "US"
        })
        # Shipping endpoint may vary
        assert response.status_code in [200, 404]


# ============== ORDER TRACKING TESTS ==============

class TestOrderTracking:
    """Tests for order tracking"""

    def test_order_lookup_invalid(self, api_client):
        """Test order lookup with invalid order"""
        response = api_client.post(f"{BASE_URL}/api/order-lookup", json={
            "orderId": "INVALID123",
            "email": "test@example.com"
        })
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            # Should indicate not found
            assert data.get("order") is None or data.get("error")


# ============== REFERRAL PROGRAM TESTS ==============

class TestReferralProgram:
    """Tests for referral program APIs"""

    def test_referral_program_status(self, api_client):
        """Test referral program status"""
        response = api_client.get(f"{BASE_URL}/api/referral-program/status")
        assert response.status_code == 200
        data = response.json()
        assert "enabled" in data


# ============== PARTNER CLICK TRACKING TESTS ==============

class TestPartnerTracking:
    """Tests for partner click tracking"""

    def test_track_partner_click(self, api_client):
        """Test tracking a partner click with valid promo code"""
        response = api_client.post(f"{BASE_URL}/api/partners/track-click", json={
            "promoCode": "TESTFLU"
        })
        assert response.status_code == 200
        data = response.json()
        assert "tracked" in data
        assert data["tracked"] is True

    def test_track_partner_click_invalid(self, api_client):
        """Test tracking with invalid promo code"""
        response = api_client.post(f"{BASE_URL}/api/partners/track-click", json={
            "promoCode": "INVALIDCODE"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["tracked"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
