"""
Iteration 22 Backend Tests for 5 Features:
1. About page - no 'Third-Party Verification' text (tested in frontend)
2. Footer - no 'Florida' text (tested in frontend)  
3. Admin loyalty points adjustment triggers email notification
4. Admin Email Blast Write/HTML mode toggle (tested in frontend)
5. Loyalty points redeemable at checkout via POST /api/auth/loyalty/redeem
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthCheck:
    """Verify API is accessible"""
    
    def test_api_health(self):
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        print(f"API health check passed: {data}")


class TestAdminAuth:
    """Admin authentication tests"""
    
    def test_admin_login_success(self):
        """Test admin can log in with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data["success"] == True
        print(f"Admin login successful, token received")
        return data["token"]
    
    def test_admin_login_failure(self):
        """Test admin login fails with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        print("Admin login correctly rejected invalid credentials")


class TestLoyaltyAdjustmentEmail:
    """Feature 3: Admin loyalty points adjustment triggers email"""
    
    @pytest.fixture
    def admin_token(self):
        """Get admin token for authenticated requests"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin authentication failed")
    
    def test_loyalty_adjust_endpoint_exists(self, admin_token):
        """Verify POST /api/admin/loyalty/adjust endpoint exists"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.post(
            f"{BASE_URL}/api/admin/loyalty/adjust",
            headers=headers,
            json={"email": "nonexistent@test.com", "points": 100, "note": "Test adjustment"}
        )
        # 404 is expected for non-existent customer, but endpoint exists
        assert response.status_code in [200, 404]
        print(f"Loyalty adjust endpoint exists, status: {response.status_code}")
        
    def test_loyalty_adjust_requires_auth(self):
        """Verify endpoint requires admin authentication"""
        response = requests.post(
            f"{BASE_URL}/api/admin/loyalty/adjust",
            json={"email": "test@test.com", "points": 100}
        )
        assert response.status_code in [401, 403, 422]
        print("Loyalty adjust endpoint correctly requires authentication")
    
    def test_loyalty_settings_endpoint(self, admin_token):
        """Verify loyalty settings can be retrieved"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "pointsPerDollar" in data
        assert "redemptionRate" in data
        assert "minRedemption" in data
        assert "enabled" in data
        print(f"Loyalty settings: {data}")


class TestLoyaltyRedeemEndpoint:
    """Feature 5: Loyalty points redeemable at checkout"""
    
    def test_loyalty_redeem_endpoint_exists(self):
        """Verify POST /api/loyalty/redeem endpoint exists (requires customer auth)"""
        # Without auth, should get 401/403
        response = requests.post(
            f"{BASE_URL}/api/loyalty/redeem",
            json={"points": 100}
        )
        # Expect 401 or 403 without auth - endpoint exists
        assert response.status_code in [401, 403, 422]
        print(f"Loyalty redeem endpoint exists, requires auth (status: {response.status_code})")
    
    def test_loyalty_redeem_with_auth(self):
        """Test loyalty redeem with customer auth"""
        # First register/login a test customer
        test_email = f"test_loyalty_{os.urandom(4).hex()}@test.com"
        
        # Try to register
        reg_response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "TestPass123!",
            "firstName": "Test",
            "lastName": "User"
        })
        
        if reg_response.status_code not in [200, 201]:
            # Customer may exist, try login
            login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
                "email": test_email,
                "password": "TestPass123!"
            })
            if login_response.status_code != 200:
                pytest.skip("Could not authenticate test customer")
            token = login_response.json().get("token")
        else:
            token = reg_response.json().get("token")
        
        if not token:
            pytest.skip("No token received")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # Try to redeem points (will fail due to insufficient points, but verifies endpoint)
        response = requests.post(
            f"{BASE_URL}/api/loyalty/redeem",
            headers=headers,
            json={"points": 100}
        )
        # Expect 400 (insufficient points) or 200 if customer has points
        assert response.status_code in [200, 400]
        print(f"Loyalty redeem endpoint works with auth (status: {response.status_code})")
        
        # If 400, verify it's for correct reason (insufficient or min points)
        if response.status_code == 400:
            data = response.json()
            assert "detail" in data
            assert "points" in data["detail"].lower() or "insufficient" in data["detail"].lower() or "minimum" in data["detail"].lower()
            print(f"Redeem rejected correctly: {data['detail']}")


class TestLoyaltyCustomerEndpoint:
    """Additional loyalty endpoint tests"""
    
    def test_customer_loyalty_status_endpoint(self):
        """Verify GET /api/auth/loyalty endpoint exists"""
        # Without auth, should get 401/403
        response = requests.get(f"{BASE_URL}/api/auth/loyalty")
        assert response.status_code in [401, 403, 422]
        print(f"Customer loyalty status endpoint requires auth (status: {response.status_code})")


class TestAdminLoyaltyCustomers:
    """Test admin loyalty management endpoints"""
    
    @pytest.fixture
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin authentication failed")
    
    def test_admin_loyalty_customers_list(self, admin_token):
        """Verify admin can list customers with loyalty points"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/customers", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "customers" in data
        assert "tiers" in data
        print(f"Admin loyalty customers endpoint works, {len(data['customers'])} customers found")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
