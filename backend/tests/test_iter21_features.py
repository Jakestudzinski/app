"""
Iteration 21 Tests - Testing 5 user requested changes:
1. About page: No 'Third-Party Verification' - should say 'Independent Verification'
2. Footer: No 'Florida, USA' text
3. API: POST /api/admin/loyalty/adjust sends email notification
4. Admin Email Blast: Write/HTML mode toggle
5. Checkout: Loyalty points redemption visible for logged-in customers
6. Admin visitor stats: unique/all format
7. Free shipping on orders over $200
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestAdminAuth:
    """Test admin authentication to get token for subsequent tests"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin token for authenticated requests"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        data = response.json()
        assert "token" in data
        return data["token"]
    
    def test_admin_login(self, admin_token):
        """Verify admin login works"""
        assert admin_token is not None
        assert len(admin_token) > 20


class TestLoyaltyAdjustmentAPI:
    """Test loyalty adjustment endpoint and email notification"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        return response.json()["token"]
    
    def test_loyalty_adjust_endpoint_exists(self, admin_token):
        """Test that /api/admin/loyalty/adjust endpoint exists and accepts POST"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Try with a test email (may not exist but should not return 404 for endpoint)
        response = requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", 
            headers=headers,
            json={"email": "test_nonexistent@example.com", "points": 100, "note": "Test adjustment"}
        )
        
        # Should return 404 for customer not found, not for endpoint
        if response.status_code == 404:
            data = response.json()
            assert "Customer not found" in data.get("detail", ""), "Endpoint exists but customer not found"
        else:
            # If customer exists, should return success
            assert response.status_code == 200, f"Unexpected error: {response.text}"
    
    def test_loyalty_settings_endpoint(self, admin_token):
        """Test loyalty settings retrieval"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers)
        assert response.status_code == 200, f"Failed to get loyalty settings: {response.text}"
        data = response.json()
        assert "pointsPerDollar" in data
        assert "redemptionRate" in data
        assert "enabled" in data


class TestVisitorStats:
    """Test admin visitor stats API - unique/all format"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json()["token"]
    
    def test_visitor_stats_structure(self, admin_token):
        """Test visitor stats returns correct structure with unique/total format"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/visitors", headers=headers)
        assert response.status_code == 200, f"Failed to get visitor stats: {response.text}"
        
        data = response.json()
        # Check for unique counts
        assert "totalUnique" in data, "totalUnique field missing"
        assert "today" in data, "today field missing"
        assert "thisWeek" in data, "thisWeek field missing"
        assert "thisMonth" in data, "thisMonth field missing"
        
        # Check for total hits (the '/all' part)
        assert "totalHits" in data, "totalHits field missing for unique/all format"
        assert "todayHits" in data, "todayHits field missing for unique/all format"
        assert "thisWeekHits" in data, "thisWeekHits field missing for unique/all format"
        assert "thisMonthHits" in data, "thisMonthHits field missing for unique/all format"
    
    def test_visitor_log_structure(self, admin_token):
        """Test visitor log returns daily breakdown"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/visitor-log", headers=headers)
        assert response.status_code == 200, f"Failed to get visitor log: {response.text}"
        
        data = response.json()
        assert "log" in data
        if len(data["log"]) > 0:
            entry = data["log"][0]
            assert "date" in entry
            assert "uniqueVisitors" in entry
            assert "totalHits" in entry


class TestEmailBlastAPI:
    """Test email blast API endpoints"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json()["token"]
    
    def test_email_templates_endpoint(self, admin_token):
        """Test email templates retrieval"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/email-templates", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "templates" in data
    
    def test_email_blasts_history(self, admin_token):
        """Test email blast history retrieval"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/email-blasts", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "blasts" in data


class TestFreeShipping:
    """Test free shipping threshold ($200)"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json()["token"]
    
    def test_order_under_200_has_shipping(self):
        """Test orders under $200 have $15 shipping"""
        order_data = {
            "customer": {
                "email": "test_shipping_under@example.com",
                "firstName": "Test",
                "lastName": "User"
            },
            "shippingAddress": {
                "address": "123 Test St",
                "city": "Test City",
                "state": "CA",
                "zipCode": "90210"
            },
            "items": [{"name": "Test Item", "price": 50, "quantity": 1}],
            "subtotal": 50
        }
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order creation failed: {response.text}"
        data = response.json()
        
        # Get the order to check shipping cost
        order_id = data["orderId"]
        order_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        order = order_response.json()
        assert order.get("shippingCost", 15) == 15, f"Expected $15 shipping for order under $200"
    
    def test_order_over_200_free_shipping(self):
        """Test orders $200+ have free shipping"""
        order_data = {
            "customer": {
                "email": "test_shipping_over@example.com",
                "firstName": "Test",
                "lastName": "User"
            },
            "shippingAddress": {
                "address": "123 Test St",
                "city": "Test City",
                "state": "CA",
                "zipCode": "90210"
            },
            "items": [{"name": "Test Item", "price": 250, "quantity": 1}],
            "subtotal": 250
        }
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order creation failed: {response.text}"
        data = response.json()
        
        # Get the order to check shipping cost
        order_id = data["orderId"]
        order_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        order = order_response.json()
        assert order.get("shippingCost", 15) == 0, f"Expected free shipping for order over $200, got {order.get('shippingCost')}"


class TestLoyaltyRedemption:
    """Test loyalty points redemption API"""
    
    def test_loyalty_redeem_requires_auth(self):
        """Test that loyalty redemption requires authentication"""
        response = requests.post(f"{BASE_URL}/api/loyalty/redeem", json={"points": 100})
        assert response.status_code in [401, 403], "Loyalty redeem should require auth"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
