"""
Iteration 24: Tests for Admin Revenue Breakdown and Price Match features
- Admin dashboard revenue breakdown (YTD, Month, Week, Day)
- Price Match Tool for Gold & Platinum members
- Admin floor price management
- Price match request log
"""
import pytest
import requests
import os
from datetime import datetime, timezone

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

@pytest.fixture(scope="module")
def api_client():
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session

@pytest.fixture(scope="module")
def admin_token(api_client):
    """Get admin authentication token"""
    response = api_client.post(f"{BASE_URL}/api/admin/login", json={
        "username": "admin",
        "password": "Peptiderichgang"
    })
    assert response.status_code == 200, f"Admin login failed: {response.text}"
    return response.json().get("token")

@pytest.fixture(scope="module")
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}

@pytest.fixture(scope="module")
def test_customer_email():
    return f"test_gold_user_{int(datetime.now(timezone.utc).timestamp())}@test.com"

@pytest.fixture(scope="module")
def test_customer_token(api_client, test_customer_email):
    """Register a test customer"""
    response = api_client.post(f"{BASE_URL}/api/auth/register", json={
        "email": test_customer_email,
        "password": "TestPass123!",
        "firstName": "TestGold",
        "lastName": "User"
    })
    if response.status_code == 200:
        return response.json().get("token")
    # If already exists, try login
    response = api_client.post(f"{BASE_URL}/api/auth/login", json={
        "email": test_customer_email,
        "password": "TestPass123!"
    })
    if response.status_code == 200:
        return response.json().get("token")
    pytest.skip("Could not create/login test customer")


# =============================================================================
# Admin Dashboard Revenue Breakdown Tests
# =============================================================================

class TestAdminRevenueBreakdown:
    """Tests for admin dashboard revenue breakdown cards"""

    def test_admin_stats_returns_revenue_breakdown(self, api_client, admin_headers):
        """GET /api/admin/stats returns revenueDay, revenueWeek, revenueMonth, revenueYTD"""
        response = api_client.get(f"{BASE_URL}/api/admin/stats", headers=admin_headers)
        assert response.status_code == 200, f"Admin stats failed: {response.text}"
        
        data = response.json()
        
        # Verify revenue breakdown fields exist
        assert "revenueDay" in data, "revenueDay field missing"
        assert "revenueWeek" in data, "revenueWeek field missing"
        assert "revenueMonth" in data, "revenueMonth field missing"
        assert "revenueYTD" in data, "revenueYTD field missing"
        
        # Verify they are numeric values
        assert isinstance(data["revenueDay"], (int, float)), "revenueDay should be numeric"
        assert isinstance(data["revenueWeek"], (int, float)), "revenueWeek should be numeric"
        assert isinstance(data["revenueMonth"], (int, float)), "revenueMonth should be numeric"
        assert isinstance(data["revenueYTD"], (int, float)), "revenueYTD should be numeric"
        
        # Values should be non-negative
        assert data["revenueDay"] >= 0, "revenueDay should be >= 0"
        assert data["revenueWeek"] >= 0, "revenueWeek should be >= 0"
        assert data["revenueMonth"] >= 0, "revenueMonth should be >= 0"
        assert data["revenueYTD"] >= 0, "revenueYTD should be >= 0"
        
        # Logical ordering: Day <= Week <= Month <= YTD
        assert data["revenueDay"] <= data["revenueWeek"], "Day revenue should be <= Week"
        assert data["revenueWeek"] <= data["revenueMonth"], "Week revenue should be <= Month"
        assert data["revenueMonth"] <= data["revenueYTD"], "Month revenue should be <= YTD"

    def test_admin_stats_also_contains_price_match_count(self, api_client, admin_headers):
        """Admin stats should include priceMatchCount"""
        response = api_client.get(f"{BASE_URL}/api/admin/stats", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "priceMatchCount" in data, "priceMatchCount field missing"
        assert isinstance(data["priceMatchCount"], int), "priceMatchCount should be integer"


# =============================================================================
# Price Match Admin Endpoints Tests
# =============================================================================

class TestAdminPriceMatchFloors:
    """Tests for admin floor price management"""

    def test_admin_get_floors(self, api_client, admin_headers):
        """GET /api/admin/price-match/floors returns floor prices"""
        response = api_client.get(f"{BASE_URL}/api/admin/price-match/floors", headers=admin_headers)
        assert response.status_code == 200, f"Get floors failed: {response.text}"
        data = response.json()
        assert "floors" in data, "floors key missing"
        assert isinstance(data["floors"], dict), "floors should be a dict"

    def test_admin_set_floor_price(self, api_client, admin_headers):
        """POST /api/admin/price-match/floors/{id} sets floor price"""
        product_id = "bpc-157"
        floor_price = 25.00
        
        response = api_client.post(
            f"{BASE_URL}/api/admin/price-match/floors/{product_id}",
            headers=admin_headers,
            json={"floorPrice": floor_price}
        )
        assert response.status_code == 200, f"Set floor failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert data.get("productId") == product_id
        assert data.get("floorPrice") == floor_price
        
        # Verify it was persisted
        response2 = api_client.get(f"{BASE_URL}/api/admin/price-match/floors", headers=admin_headers)
        assert response2.status_code == 200
        floors = response2.json().get("floors", {})
        assert product_id in floors, f"{product_id} should be in floors"
        assert floors[product_id] == floor_price

    def test_admin_get_price_match_log(self, api_client, admin_headers):
        """GET /api/admin/price-match/log returns request log"""
        response = api_client.get(f"{BASE_URL}/api/admin/price-match/log", headers=admin_headers)
        assert response.status_code == 200, f"Get log failed: {response.text}"
        data = response.json()
        assert "logs" in data, "logs key missing"
        assert isinstance(data["logs"], list), "logs should be a list"


# =============================================================================
# Price Match Customer Endpoints Tests
# =============================================================================

class TestPriceMatchCheck:
    """Tests for customer price match check endpoint"""

    def test_price_match_requires_auth(self, api_client):
        """POST /api/price-match/check requires authentication"""
        response = api_client.post(f"{BASE_URL}/api/price-match/check", json={
            "url": "https://example.com/product",
            "productId": "bpc-157"
        })
        # Should return 401 or 403 without token
        assert response.status_code in [401, 403], "Should require auth"

    def test_price_match_requires_gold_or_platinum(self, api_client, test_customer_token):
        """POST /api/price-match/check returns 403 for non-Gold customers"""
        # New customer has 0 points, so should be Bronze tier
        response = api_client.post(
            f"{BASE_URL}/api/price-match/check",
            headers={"Authorization": f"Bearer {test_customer_token}", "Content-Type": "application/json"},
            json={
                "url": "https://peptidescienc.com/bpc-157",
                "productId": "bpc-157"
            }
        )
        # Should fail with 403 since customer is not Gold/Platinum
        assert response.status_code == 403, f"Non-Gold should get 403, got {response.status_code}: {response.text}"
        assert "Gold" in response.json().get("detail", "") or "Platinum" in response.json().get("detail", "")

    def test_get_active_price_matches(self, api_client, test_customer_token):
        """GET /api/price-match/active returns active matches for customer"""
        response = api_client.get(
            f"{BASE_URL}/api/price-match/active",
            headers={"Authorization": f"Bearer {test_customer_token}"}
        )
        assert response.status_code == 200, f"Get active failed: {response.text}"
        data = response.json()
        assert "matches" in data, "matches key missing"
        assert isinstance(data["matches"], dict), "matches should be a dict"


# =============================================================================
# Price Match with Gold Customer (Manual Tier Upgrade)
# =============================================================================

class TestPriceMatchWithGoldCustomer:
    """Tests requiring a Gold tier customer"""

    @pytest.fixture(scope="class")
    def gold_customer_email(self):
        return f"test_gold_{int(datetime.now(timezone.utc).timestamp())}@test.com"

    @pytest.fixture(scope="class")
    def gold_customer_setup(self, api_client, gold_customer_email, admin_headers):
        """Create and upgrade a customer to Gold tier"""
        # Register customer
        response = api_client.post(f"{BASE_URL}/api/auth/register", json={
            "email": gold_customer_email,
            "password": "GoldPass123!",
            "firstName": "Gold",
            "lastName": "Customer"
        })
        if response.status_code != 200:
            # Try login if already exists
            response = api_client.post(f"{BASE_URL}/api/auth/login", json={
                "email": gold_customer_email,
                "password": "GoldPass123!"
            })
        
        if response.status_code != 200:
            pytest.skip("Could not create Gold test customer")
        
        token = response.json().get("token")
        
        # Adjust points to Gold tier (2000+ lifetime points)
        adj_response = api_client.post(
            f"{BASE_URL}/api/admin/loyalty/adjust",
            headers=admin_headers,
            json={
                "email": gold_customer_email,
                "points": 2500,
                "note": "Test elevation to Gold tier"
            }
        )
        if adj_response.status_code != 200:
            pytest.skip(f"Could not elevate customer to Gold: {adj_response.text}")
        
        return {"token": token, "email": gold_customer_email}

    def test_gold_customer_can_access_price_match(self, api_client, gold_customer_setup, admin_headers):
        """Gold customer can use price match (may fail to scrape but shouldn't get 403)"""
        token = gold_customer_setup["token"]
        
        # First ensure floor price is set for the product
        api_client.post(
            f"{BASE_URL}/api/admin/price-match/floors/bpc-157",
            headers=admin_headers,
            json={"floorPrice": 20.00}
        )
        
        # Also ensure product pricing exists
        api_client.post(
            f"{BASE_URL}/api/admin/pricing/bpc-157",
            headers=admin_headers,
            json={"singlePrice": 45.00}
        )
        
        # Try price match with a test URL
        response = api_client.post(
            f"{BASE_URL}/api/price-match/check",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={
                "url": "https://httpbin.org/html",  # Test URL that won't have a price
                "productId": "bpc-157"
            }
        )
        
        # Gold customer should NOT get 403 (tier check should pass)
        # May get 200 with success=False due to scraping failure, but not 403
        assert response.status_code != 403, f"Gold customer should not get 403: {response.text}"
        
        # The response should be 200 with either success or error about scraping
        assert response.status_code == 200
        data = response.json()
        
        # Either succeeded or failed to scrape (not tier rejection)
        assert "success" in data or "error" in data or "belowFloor" in data

    def test_price_match_validates_url_format(self, api_client, gold_customer_setup):
        """Price match requires valid URL format"""
        token = gold_customer_setup["token"]
        
        response = api_client.post(
            f"{BASE_URL}/api/price-match/check",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={
                "url": "not-a-valid-url",
                "productId": "bpc-157"
            }
        )
        # Should get 400 for invalid URL
        assert response.status_code == 400
        assert "URL" in response.json().get("detail", "")


# =============================================================================
# Integration: Admin Inventory Floor Price Input
# =============================================================================

class TestAdminInventoryFloorPrice:
    """Test admin inventory page floor price integration"""

    def test_admin_pricing_endpoint_exists(self, api_client, admin_headers):
        """GET /api/admin/pricing returns pricing data"""
        response = api_client.get(f"{BASE_URL}/api/admin/pricing", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "pricing" in data

    def test_admin_can_update_product_pricing(self, api_client, admin_headers):
        """POST /api/admin/pricing/{id} updates product pricing"""
        response = api_client.post(
            f"{BASE_URL}/api/admin/pricing/bpc-157",
            headers=admin_headers,
            json={
                "singlePrice": 45.00,
                "bulkPrice": 380.00,
                "onSale": False
            }
        )
        assert response.status_code == 200
        assert response.json().get("success") is True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
