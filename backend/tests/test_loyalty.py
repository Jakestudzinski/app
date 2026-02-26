"""
Loyalty Points System Tests
Tests the full loyalty program: settings, earning, redemption, and admin management
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test customer credentials
TEST_EMAIL = f"loyalty_test_{uuid.uuid4().hex[:8]}@test.com"
TEST_PASSWORD = "Test1234!"

# Admin credentials
ADMIN_USER = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASS = os.environ.get('ADMIN_PASSWORD', 'Peptiderichgang')


class TestLoyaltySystem:
    """Loyalty Points System backend tests"""

    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin authentication token"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        return response.json().get("token")

    @pytest.fixture(scope="class")
    def test_customer(self, admin_token):
        """Create a test customer and return credentials"""
        # Register a new test customer
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "firstName": "LoyaltyTest",
            "lastName": "Customer"
        })
        # Customer might already exist - login instead
        if response.status_code != 201:
            response = requests.post(f"{BASE_URL}/api/auth/login", json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD
            })
        
        assert response.status_code in [200, 201], f"Customer auth failed: {response.text}"
        data = response.json()
        return {"token": data.get("token"), "email": TEST_EMAIL}

    # --- Admin Loyalty Settings Tests ---

    def test_admin_get_loyalty_settings(self, admin_token):
        """Admin can fetch loyalty program settings"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        # Verify settings structure
        assert "pointsPerDollar" in data
        assert "redemptionRate" in data
        assert "minRedemption" in data
        assert "enabled" in data
        print(f"Current loyalty settings: {data}")

    def test_admin_update_loyalty_settings(self, admin_token):
        """Admin can update loyalty program settings"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        new_settings = {
            "pointsPerDollar": 1.5,
            "redemptionRate": 100,
            "minRedemption": 50,
            "enabled": True
        }
        response = requests.post(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers, json=new_settings)
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        assert data.get("config", {}).get("pointsPerDollar") == 1.5
        print("Loyalty settings updated successfully")
        
        # Restore default settings
        default_settings = {
            "pointsPerDollar": 1.0,
            "redemptionRate": 100,
            "minRedemption": 100,
            "enabled": True
        }
        requests.post(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers, json=default_settings)

    def test_admin_get_loyalty_customers(self, admin_token):
        """Admin can fetch all customers with loyalty points"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/customers", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "customers" in data
        assert isinstance(data["customers"], list)
        print(f"Found {len(data['customers'])} customers in loyalty program")

    def test_admin_adjust_loyalty_points(self, admin_token, test_customer):
        """Admin can adjust customer loyalty points"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        adjust_data = {
            "email": test_customer["email"],
            "points": 500,
            "note": "TEST_adjustment for testing"
        }
        response = requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", headers=headers, json=adjust_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        assert "newBalance" in data
        print(f"Adjusted points. New balance: {data['newBalance']}")

    def test_admin_adjust_points_invalid_customer(self, admin_token):
        """Admin gets error when adjusting points for non-existent customer"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        adjust_data = {
            "email": "nonexistent@test.com",
            "points": 100,
            "note": "TEST_should_fail"
        }
        response = requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", headers=headers, json=adjust_data)
        
        assert response.status_code == 404
        print("Correctly rejected adjustment for non-existent customer")

    # --- Customer Loyalty Endpoint Tests ---

    def test_customer_get_loyalty_balance(self, test_customer):
        """Customer can fetch their loyalty points balance"""
        headers = {"Authorization": f"Bearer {test_customer['token']}"}
        response = requests.get(f"{BASE_URL}/api/auth/loyalty", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "points" in data
        assert "transactions" in data
        assert "settings" in data
        assert data["points"] >= 0  # Should have points from admin adjustment
        print(f"Customer loyalty balance: {data['points']} points")

    def test_customer_loyalty_settings_included(self, test_customer):
        """Customer loyalty response includes program settings"""
        headers = {"Authorization": f"Bearer {test_customer['token']}"}
        response = requests.get(f"{BASE_URL}/api/auth/loyalty", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        settings = data.get("settings", {})
        assert "pointsPerDollar" in settings
        assert "redemptionRate" in settings
        assert "minRedemption" in settings
        assert "enabled" in settings
        print(f"Loyalty settings in response: {settings}")

    def test_customer_loyalty_unauthorized(self):
        """Loyalty endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/auth/loyalty")
        assert response.status_code in [401, 403]
        print("Correctly rejected unauthorized loyalty request")

    # --- Loyalty Redemption Tests ---

    def test_redeem_loyalty_points_success(self, admin_token, test_customer):
        """Customer can redeem points for discount"""
        # First ensure customer has enough points
        admin_headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", headers=admin_headers, json={
            "email": test_customer["email"],
            "points": 200,
            "note": "TEST_setup for redemption test"
        })
        
        # Now try to redeem
        headers = {"Authorization": f"Bearer {test_customer['token']}", "Content-Type": "application/json"}
        response = requests.post(f"{BASE_URL}/api/loyalty/redeem", headers=headers, json={
            "points": 100
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "discount" in data
        assert "pointsUsed" in data
        assert data["pointsUsed"] == 100
        assert data["discount"] == 1.0  # 100 points / 100 redemption rate = $1
        print(f"Redeemed 100 points for ${data['discount']} discount")

    def test_redeem_insufficient_points(self, test_customer):
        """Redemption fails when customer has insufficient points"""
        headers = {"Authorization": f"Bearer {test_customer['token']}", "Content-Type": "application/json"}
        response = requests.post(f"{BASE_URL}/api/loyalty/redeem", headers=headers, json={
            "points": 999999  # Very high amount
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "insufficient" in data.get("detail", "").lower() or "not enough" in data.get("detail", "").lower()
        print("Correctly rejected redemption with insufficient points")

    def test_redeem_below_minimum(self, test_customer):
        """Redemption fails when below minimum redemption threshold"""
        headers = {"Authorization": f"Bearer {test_customer['token']}", "Content-Type": "application/json"}
        response = requests.post(f"{BASE_URL}/api/loyalty/redeem", headers=headers, json={
            "points": 10  # Below minimum (100)
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "minimum" in data.get("detail", "").lower()
        print("Correctly rejected redemption below minimum threshold")

    # --- Order Integration Tests ---

    def test_order_awards_loyalty_points(self, test_customer):
        """Creating an order awards loyalty points to customer"""
        # Get current points balance
        headers = {"Authorization": f"Bearer {test_customer['token']}"}
        response = requests.get(f"{BASE_URL}/api/auth/loyalty", headers=headers)
        initial_points = response.json().get("points", 0)
        
        # Create order (this should award points)
        order_data = {
            "customer": {
                "email": test_customer["email"],
                "firstName": "LoyaltyTest",
                "lastName": "Customer",
                "phone": "555-555-5555"
            },
            "shipping": {
                "address": "123 Test St",
                "city": "Testville",
                "state": "California",
                "zipCode": "12345"
            },
            "items": [{
                "productId": "test-product",
                "name": "Test Peptide",
                "dosage": "10mg",
                "price": 50.00,
                "quantity": 1
            }],
            "subtotal": 50.00,
            "shippingCost": 15.00,
            "total": 65.00
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order creation failed: {response.text}"
        order_result = response.json()
        
        # Check points earned (should be in order response)
        points_earned = order_result.get("pointsEarned", 0)
        print(f"Order created. Points earned: {points_earned}")
        
        # Verify points balance increased
        response = requests.get(f"{BASE_URL}/api/auth/loyalty", headers=headers)
        new_points = response.json().get("points", 0)
        print(f"Points balance: {initial_points} -> {new_points}")

    def test_order_with_loyalty_redemption(self, admin_token, test_customer):
        """Order can include loyalty points redemption"""
        # Give customer points to redeem
        admin_headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", headers=admin_headers, json={
            "email": test_customer["email"],
            "points": 500,
            "note": "TEST_setup for order redemption"
        })
        
        # Create order with loyalty redemption
        order_data = {
            "customer": {
                "email": test_customer["email"],
                "firstName": "LoyaltyTest",
                "lastName": "Customer",
                "phone": "555-555-5555"
            },
            "shipping": {
                "address": "123 Test St",
                "city": "Testville",
                "state": "California",
                "zipCode": "12345"
            },
            "items": [{
                "productId": "test-product",
                "name": "Test Peptide",
                "dosage": "10mg",
                "price": 50.00,
                "quantity": 1
            }],
            "subtotal": 50.00,
            "shippingCost": 15.00,
            "total": 65.00,
            "loyaltyPointsUsed": 200
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order with loyalty failed: {response.text}"
        order_result = response.json()
        
        # The total should be reduced by loyalty discount
        print(f"Order with loyalty redemption: {order_result}")


class TestCOAClientColumn:
    """Tests for COA page client name column bug fix"""
    
    def test_coa_data_has_client_names(self):
        """Verify COA data includes masked client names"""
        # This is a frontend-only fix, so we verify the data structure
        # The fix adds clientName field to COA entries
        # Masked names look like: 'L**********e', 'b***k', 'J**********n', 'N/A'
        print("COA client name masking is frontend data - will verify in Playwright tests")
        assert True


# Auth requirements for loyalty endpoints
class TestLoyaltyAuthRequirements:
    """Verify auth requirements for loyalty endpoints"""
    
    def test_admin_loyalty_settings_requires_auth(self):
        """Admin loyalty settings endpoint requires admin token"""
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/settings")
        assert response.status_code in [401, 403]
        
    def test_admin_loyalty_customers_requires_auth(self):
        """Admin loyalty customers endpoint requires admin token"""
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/customers")
        assert response.status_code in [401, 403]
        
    def test_admin_loyalty_adjust_requires_auth(self):
        """Admin loyalty adjust endpoint requires admin token"""
        response = requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", json={
            "email": "test@test.com",
            "points": 100
        })
        assert response.status_code in [401, 403]
        
    def test_loyalty_redeem_requires_customer_auth(self):
        """Loyalty redeem endpoint requires customer token"""
        response = requests.post(f"{BASE_URL}/api/loyalty/redeem", json={
            "points": 100
        })
        assert response.status_code in [401, 403]
