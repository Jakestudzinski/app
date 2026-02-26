"""
Backend API tests for Red Pepper Labs Admin Panel
Tests: Admin auth, stats, orders, subscribers, messages, contact form, order creation
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials from backend/.env
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"


class TestHealthCheck:
    """Health check - verify API is accessible"""
    
    def test_api_root(self):
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        print(f"✓ API root accessible: {data}")


class TestAdminAuth:
    """Admin authentication endpoints"""
    
    def test_admin_login_success(self):
        """Test login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "token" in data
        assert len(data["token"]) > 0
        print(f"✓ Admin login successful, token received")
        return data["token"]
    
    def test_admin_login_invalid(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "wronguser",
            "password": "wrongpass"
        })
        assert response.status_code == 401
        print("✓ Invalid login rejected with 401")
    
    def test_admin_verify_valid_token(self):
        """Test token verification"""
        # First get a token
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        token = login_resp.json()["token"]
        
        # Verify it
        response = requests.get(f"{BASE_URL}/api/admin/verify", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        assert data.get("username") == ADMIN_USERNAME
        print(f"✓ Token verification successful: {data}")
    
    def test_admin_verify_invalid_token(self):
        """Test verification with invalid token"""
        response = requests.get(f"{BASE_URL}/api/admin/verify", headers={
            "Authorization": "Bearer invalid_token_here"
        })
        assert response.status_code == 401
        print("✓ Invalid token rejected with 401")


@pytest.fixture
def admin_token():
    """Get admin token for authenticated tests"""
    response = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    if response.status_code != 200:
        pytest.skip("Admin login failed - skipping authenticated tests")
    return response.json()["token"]


class TestAdminStats:
    """Admin dashboard stats endpoint"""
    
    def test_get_stats(self, admin_token):
        """Test dashboard stats retrieval"""
        response = requests.get(f"{BASE_URL}/api/admin/stats", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        
        # Verify all expected fields are present
        expected_fields = ["totalOrders", "pendingOrders", "shippedOrders", 
                         "completedOrders", "totalSubscribers", "newMessages", "totalRevenue"]
        for field in expected_fields:
            assert field in data, f"Missing field: {field}"
        
        # Verify types
        assert isinstance(data["totalOrders"], int)
        assert isinstance(data["totalRevenue"], (int, float))
        print(f"✓ Admin stats: {data}")
    
    def test_stats_requires_auth(self):
        """Test stats endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/stats")
        assert response.status_code in [401, 403]
        print("✓ Stats endpoint requires auth")


class TestAdminOrders:
    """Admin orders management endpoints"""
    
    def test_get_orders(self, admin_token):
        """Test get all orders"""
        response = requests.get(f"{BASE_URL}/api/admin/orders", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        assert "orders" in data
        assert isinstance(data["orders"], list)
        print(f"✓ Admin orders list: {data['count']} orders")
    
    def test_orders_requires_auth(self):
        """Test orders endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/orders")
        assert response.status_code in [401, 403]
        print("✓ Orders endpoint requires auth")


class TestAdminSubscribers:
    """Admin newsletter subscribers endpoint"""
    
    def test_get_subscribers(self, admin_token):
        """Test get all subscribers"""
        response = requests.get(f"{BASE_URL}/api/admin/subscribers", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "active" in data
        assert "subscribers" in data
        assert isinstance(data["subscribers"], list)
        print(f"✓ Admin subscribers: {data['active']} active of {data['total']} total")
    
    def test_subscribers_requires_auth(self):
        """Test subscribers endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/subscribers")
        assert response.status_code in [401, 403]
        print("✓ Subscribers endpoint requires auth")


class TestAdminMessages:
    """Admin contact messages endpoint"""
    
    def test_get_messages(self, admin_token):
        """Test get all contact messages"""
        response = requests.get(f"{BASE_URL}/api/admin/messages", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        assert "messages" in data
        assert isinstance(data["messages"], list)
        print(f"✓ Admin messages: {data['count']} messages")
    
    def test_messages_requires_auth(self):
        """Test messages endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/messages")
        assert response.status_code in [401, 403]
        print("✓ Messages endpoint requires auth")


class TestContactForm:
    """Public contact form endpoint"""
    
    def test_submit_contact_form(self):
        """Test contact form submission"""
        response = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "TEST_User",
            "email": "test@example.com",
            "inquiryType": "General Inquiry",
            "subject": "Test Subject",
            "message": "This is a test message from automated tests."
        })
        assert response.status_code == 200, f"Contact form failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "message" in data
        print(f"✓ Contact form submitted: {data}")
    
    def test_contact_form_validation(self):
        """Test contact form with missing fields"""
        response = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "Test"
            # Missing required fields
        })
        assert response.status_code == 422  # Validation error
        print("✓ Contact form validates required fields")


class TestOrderCreation:
    """Order creation endpoint"""
    
    def test_create_order(self):
        """Test creating a new order"""
        order_data = {
            "customer": {
                "firstName": "TEST",
                "lastName": "Order",
                "email": "test@example.com",
                "phone": "555-1234"
            },
            "shipping": {
                "address": "123 Test Street",
                "apartment": "Apt 1",
                "city": "Test City",
                "state": "FL",
                "zipCode": "12345"
            },
            "items": [
                {
                    "name": "Test Peptide",
                    "dosage": "10mg",
                    "quantity": 1,
                    "price": 49.99,
                    "isBulk": False
                }
            ],
            "subtotal": 49.99,
            "total": 64.99  # subtotal + $15 shipping
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Order creation failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "orderId" in data
        assert data["orderId"].startswith("RPL-")
        print(f"✓ Order created: {data['orderId']}")
        return data["orderId"]
    
    def test_get_order_by_id(self):
        """Test creating and retrieving an order"""
        # First create
        order_data = {
            "customer": {
                "firstName": "TEST",
                "lastName": "GetOrder",
                "email": "test2@example.com",
                "phone": "555-5678"
            },
            "shipping": {
                "address": "456 Test Ave",
                "city": "Test Town",
                "state": "CA",
                "zipCode": "98765"
            },
            "items": [{"name": "Test Product", "dosage": "5mg", "quantity": 2, "price": 29.99}],
            "subtotal": 59.98,
            "total": 74.98
        }
        
        create_resp = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert create_resp.status_code == 200
        order_id = create_resp.json()["orderId"]
        
        # Then get
        get_resp = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_resp.status_code == 200
        order = get_resp.json()
        assert order["orderId"] == order_id
        assert order["customer"]["email"] == "test2@example.com"
        assert order["status"] == "pending"
        assert order["paymentStatus"] == "unpaid"
        print(f"✓ Order retrieved: {order_id} with status {order['status']}")


class TestNewsletterSubscription:
    """Newsletter subscription endpoint"""
    
    def test_subscribe_newsletter(self):
        """Test newsletter subscription"""
        import uuid
        unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
        
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": unique_email
        })
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        print(f"✓ Newsletter subscription: {unique_email}")
    
    def test_subscribe_invalid_email(self):
        """Test newsletter with invalid email"""
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": "not-an-email"
        })
        assert response.status_code == 400
        print("✓ Invalid email rejected")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
