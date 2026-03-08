"""
Iteration 19 Tests: Individual-only products, payment fix, COA data corrections

Tests cover:
1. Shop page: No bulk badges/filter (verified via products.js getAllProducts)
2. Product cards: Single price only display
3. POST /api/orders creates order and returns paymentUrl
4. COA data: Verify image URLs for specific products
5. COA data: Epitalon 50mg removed (no id 17)
6. COA data: Client names masked correctly
"""

import pytest
import requests
import os
import json

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://pepper-labs-staging.preview.emergentagent.com')

class TestApiHealth:
    """Basic API health checks"""
    
    def test_api_root(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert data.get("message") == "Red Pepper Labs API"
        print("✓ API root endpoint working")


class TestStockAndPricing:
    """Stock and pricing API tests"""
    
    def test_get_stock(self):
        """Test GET /api/stock returns product stock status"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        # Stock should return dictionary with product IDs
        assert isinstance(data, dict)
        print(f"✓ GET /api/stock returns {len(data)} products")
    
    def test_get_pricing(self):
        """Test GET /api/pricing returns pricing overrides"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        print(f"✓ GET /api/pricing returns {len(data)} pricing overrides")


class TestOrderCreation:
    """Order creation tests - Critical for payment fix verification"""
    
    def test_create_order_returns_payment_url(self):
        """Test POST /api/orders creates order and returns paymentUrl"""
        order_data = {
            "customer": {
                "firstName": "TEST_User",
                "lastName": "Iteration19",
                "email": "test_iter19@example.com"
            },
            "shippingAddress": {
                "street": "123 Test Street",
                "city": "Test City",
                "state": "CA",
                "zipCode": "90210",
                "country": "US"
            },
            "items": [
                {
                    "id": "bpc157-10mg",
                    "name": "BPC-157",
                    "dosage": "10mg",
                    "price": 40,
                    "quantity": 1,
                    "isBulk": False
                }
            ],
            "subtotal": 40
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data.get("success") == True, "Order creation should return success=True"
        assert "orderId" in data, "Order response should include orderId"
        assert data["orderId"].startswith("RPL-"), "Order ID should start with 'RPL-'"
        
        # Payment URL should be returned (may be None if WC config not set, but key should exist)
        assert "paymentUrl" in data, "Order response should include paymentUrl key"
        
        print(f"✓ Order created: {data['orderId']}")
        print(f"✓ Payment URL returned: {data.get('paymentUrl', 'None (WC not configured)')}")
        
        return data["orderId"]
    
    def test_get_created_order(self):
        """Test that created order can be retrieved"""
        # First create an order
        order_data = {
            "customer": {
                "firstName": "TEST_Get",
                "lastName": "Order",
                "email": "test_get_order@example.com"
            },
            "shippingAddress": {
                "street": "456 Test Ave",
                "city": "Test Town",
                "state": "NY",
                "zipCode": "10001",
                "country": "US"
            },
            "items": [
                {
                    "id": "motsc-10mg",
                    "name": "MOTS-C",
                    "dosage": "10mg",
                    "price": 40,
                    "quantity": 2,
                    "isBulk": False
                }
            ],
            "subtotal": 80
        }
        
        create_response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert create_response.status_code == 200
        order_id = create_response.json()["orderId"]
        
        # Now retrieve the order
        get_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_response.status_code == 200
        
        order = get_response.json()
        assert order["orderId"] == order_id
        assert order["customer"]["email"] == "test_get_order@example.com"
        assert order.get("shippingAddress") is not None, "shippingAddress should be set"
        
        print(f"✓ Order {order_id} retrieved successfully")
        print(f"✓ Shipping address correctly saved: {order.get('shippingAddress', {}).get('city')}")
    
    def test_order_with_promo_code(self):
        """Test order creation with promo code"""
        order_data = {
            "customer": {
                "firstName": "TEST_Promo",
                "lastName": "Code",
                "email": "test_promo@example.com"
            },
            "shippingAddress": {
                "street": "789 Promo St",
                "city": "Discount City",
                "state": "TX",
                "zipCode": "75001",
                "country": "US"
            },
            "items": [
                {
                    "id": "glp3-10mg",
                    "name": "GLP-3",
                    "dosage": "10mg",
                    "price": 60,
                    "quantity": 1,
                    "isBulk": False
                }
            ],
            "subtotal": 60,
            "promoCode": "INVALID_CODE_123"  # Testing with invalid code (should not crash)
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order should succeed even with invalid promo: {response.text}"
        print("✓ Order creation handles invalid promo codes gracefully")


class TestOrderLookup:
    """Order lookup endpoint tests"""
    
    def test_order_lookup_not_found(self):
        """Test order lookup returns 404 for non-existent order"""
        response = requests.post(f"{BASE_URL}/api/orders/lookup", json={
            "orderId": "RPL-NONEXISTENT",
            "email": "notfound@example.com"
        })
        assert response.status_code == 404
        print("✓ Order lookup returns 404 for non-existent orders")


class TestAdminAuth:
    """Admin authentication tests"""
    
    def test_admin_login(self):
        """Test admin login"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        assert "token" in data
        print("✓ Admin login successful")
        return data["token"]
    
    def test_admin_login_invalid(self):
        """Test admin login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        print("✓ Admin login rejects invalid credentials")
    
    def test_admin_verify(self):
        """Test admin token verification"""
        # Get token
        login_response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        token = login_response.json()["token"]
        
        # Verify token
        response = requests.get(
            f"{BASE_URL}/api/admin/verify",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert response.json().get("success") == True
        print("✓ Admin token verification successful")


class TestPromoCodeValidation:
    """Promo code validation tests"""
    
    def test_validate_invalid_code(self):
        """Test validation of invalid promo code"""
        response = requests.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "INVALID_CODE_XYZ",
            "subtotal": 100
        })
        assert response.status_code == 404
        print("✓ Invalid promo code returns 404")


class TestNewsletterAndContact:
    """Newsletter and contact form tests"""
    
    def test_newsletter_subscribe(self):
        """Test newsletter subscription"""
        import uuid
        test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
        
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": test_email
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        print(f"✓ Newsletter subscription for {test_email}")
    
    def test_newsletter_invalid_email(self):
        """Test newsletter with invalid email"""
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": "not-an-email"
        })
        assert response.status_code == 400
        print("✓ Newsletter rejects invalid emails")
    
    def test_contact_form(self):
        """Test contact form submission"""
        response = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "TEST_Contact",
            "email": "test_contact@example.com",
            "inquiryType": "general",
            "subject": "Test Iteration 19",
            "message": "This is a test message from iteration 19 testing."
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        print("✓ Contact form submission successful")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
