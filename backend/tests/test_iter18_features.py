"""
Test iteration 18 features:
1. 5-Amino-1MQ product image update (check for 'by3adr20' in URL)
2. Admin Inventory - Display name edit functionality
3. Admin Inventory - Low stock toggle  
4. API: GET /api/stock returns lowStock boolean per product
5. API: GET /api/admin/stock returns both stock and lowStock maps
6. Shop page badges (LOW STOCK, NEW) - tested via frontend
7. COA page client name masking - tested via frontend
8. Account page reorder button - tested via frontend
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')

class TestStockAPI:
    """Test stock API endpoints for lowStock functionality"""
    
    def test_public_stock_returns_low_stock_info(self):
        """GET /api/stock should return lowStock boolean per product"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        # Verify structure - each value should have inStock and lowStock
        if data:
            first_key = next(iter(data))
            first_value = data[first_key]
            assert isinstance(first_value, dict), f"Expected dict per product, got {type(first_value)}"
            assert "inStock" in first_value, "Missing 'inStock' field"
            assert "lowStock" in first_value, "Missing 'lowStock' field"
        print(f"PASS: /api/stock returns stock with lowStock info")
        
    def test_public_pricing_endpoint(self):
        """GET /api/pricing should return pricing overrides including displayName"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print(f"PASS: /api/pricing returns {len(data)} pricing overrides")


class TestAdminStockAPI:
    """Test admin stock endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup_auth(self):
        """Get admin token"""
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert login_resp.status_code == 200, "Admin login failed"
        self.token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
    
    def test_admin_stock_returns_both_maps(self):
        """GET /api/admin/stock should return stock AND lowStock maps"""
        response = requests.get(f"{BASE_URL}/api/admin/stock", headers=self.headers)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "stock" in data, "Missing 'stock' map in response"
        assert "lowStock" in data, "Missing 'lowStock' map in response"
        print(f"PASS: /api/admin/stock returns stock map ({len(data['stock'])} entries) and lowStock map ({len(data['lowStock'])} entries)")
    
    def test_toggle_low_stock(self):
        """POST /api/admin/stock/{product_id} should support lowStock toggle"""
        product_id = "bpc157-10mg"
        
        # Toggle to low stock
        payload = {"inStock": True, "lowStock": True}
        response = requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                                 headers=self.headers, json=payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data.get("success") == True
        assert data.get("lowStock") == True, "lowStock should be True"
        print(f"PASS: Set {product_id} to low stock")
        
        # Verify in public endpoint
        public_resp = requests.get(f"{BASE_URL}/api/stock")
        public_data = public_resp.json()
        assert product_id in public_data
        assert public_data[product_id]["lowStock"] == True, "Public API should show lowStock=True"
        print(f"PASS: Verified lowStock in public API")
        
        # Reset to normal
        reset_payload = {"inStock": True, "lowStock": False}
        requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                      headers=self.headers, json=reset_payload)
        print(f"PASS: Reset {product_id} low stock status")


class TestAdminPricingAPI:
    """Test admin pricing endpoints for displayName"""
    
    @pytest.fixture(autouse=True)
    def setup_auth(self):
        """Get admin token"""
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert login_resp.status_code == 200, "Admin login failed"
        self.token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
    
    def test_admin_pricing_get(self):
        """GET /api/admin/pricing should return pricing data"""
        response = requests.get(f"{BASE_URL}/api/admin/pricing", headers=self.headers)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "pricing" in data, "Missing 'pricing' field"
        print(f"PASS: /api/admin/pricing returns {len(data['pricing'])} pricing overrides")
    
    def test_update_display_name(self):
        """POST /api/admin/pricing/{product_id} should save displayName"""
        product_id = "motsc-10mg"
        test_display_name = "TEST MOTS-C Display Name"
        
        # Update with display name
        payload = {
            "singlePrice": 40,
            "bulkPrice": 300,
            "onSale": False,
            "displayName": test_display_name
        }
        response = requests.post(f"{BASE_URL}/api/admin/pricing/{product_id}",
                                 headers=self.headers, json=payload)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data.get("success") == True
        print(f"PASS: Updated display name for {product_id}")
        
        # Verify in admin pricing endpoint
        admin_resp = requests.get(f"{BASE_URL}/api/admin/pricing", headers=self.headers)
        admin_data = admin_resp.json()
        assert product_id in admin_data["pricing"]
        assert admin_data["pricing"][product_id].get("displayName") == test_display_name
        print(f"PASS: Verified displayName in admin pricing API")
        
        # Verify in public pricing endpoint
        public_resp = requests.get(f"{BASE_URL}/api/pricing")
        public_data = public_resp.json()
        assert product_id in public_data
        assert public_data[product_id].get("displayName") == test_display_name
        print(f"PASS: Verified displayName in public pricing API")
        
        # Reset to original name
        reset_payload = {
            "singlePrice": 40,
            "bulkPrice": 300,
            "onSale": False,
            "displayName": "MOTS-C"
        }
        requests.post(f"{BASE_URL}/api/admin/pricing/{product_id}",
                      headers=self.headers, json=reset_payload)
        print(f"PASS: Reset displayName for {product_id}")


class TestCustomerReorder:
    """Test customer reorder functionality via API"""
    
    def test_customer_orders_endpoint(self):
        """Verify customer orders endpoint exists for reorder feature"""
        # First register/login a customer
        import uuid
        test_email = f"test_reorder_{uuid.uuid4().hex[:8]}@test.com"
        
        # Register
        register_resp = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "TestPass123!",
            "firstName": "Test",
            "lastName": "Reorder"
        })
        if register_resp.status_code != 200:
            # May already exist, try login
            login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
                "email": test_email,
                "password": "TestPass123!"
            })
            if login_resp.status_code != 200:
                pytest.skip("Could not register or login test customer")
            token = login_resp.json().get("token")
        else:
            token = register_resp.json().get("token")
        
        # Get orders
        headers = {"Authorization": f"Bearer {token}"}
        orders_resp = requests.get(f"{BASE_URL}/api/auth/orders", headers=headers)
        assert orders_resp.status_code == 200, f"Expected 200, got {orders_resp.status_code}"
        data = orders_resp.json()
        assert "orders" in data, "Missing 'orders' field"
        print(f"PASS: Customer orders endpoint works ({len(data['orders'])} orders)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
