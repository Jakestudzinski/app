"""
Iteration 20 Tests: Visitor Tracking + Free Shipping APIs
Features:
1. POST /api/track-visit - Track unique visitors by IP
2. GET /api/admin/visitors - Visitor analytics stats (requires auth)
3. GET /api/admin/visitor-log - Daily visitor log (requires auth)
4. POST /api/orders - Free shipping when subtotal >= $200
5. POST /api/auth/login - Proper error message handling
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestVisitorTracking:
    """Test visitor tracking endpoints."""
    
    def test_track_visit_success(self):
        """POST /api/track-visit should record a visit."""
        response = requests.post(f"{BASE_URL}/api/track-visit")
        assert response.status_code == 200
        data = response.json()
        assert data.get("ok") == True
        print("PASS: POST /api/track-visit returns ok:true")
    
    def test_admin_visitors_requires_auth(self):
        """GET /api/admin/visitors should require auth."""
        response = requests.get(f"{BASE_URL}/api/admin/visitors")
        assert response.status_code == 403 or response.status_code == 401
        print("PASS: GET /api/admin/visitors requires authentication")
    
    def test_admin_visitor_log_requires_auth(self):
        """GET /api/admin/visitor-log should require auth."""
        response = requests.get(f"{BASE_URL}/api/admin/visitor-log")
        assert response.status_code == 403 or response.status_code == 401
        print("PASS: GET /api/admin/visitor-log requires authentication")


class TestAdminVisitorStats:
    """Test admin visitor stats with authentication."""
    
    @pytest.fixture
    def admin_token(self):
        """Get admin auth token."""
        res = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        if res.status_code == 200:
            return res.json().get("token")
        pytest.skip("Admin login failed")
    
    def test_admin_visitors_returns_stats(self, admin_token):
        """GET /api/admin/visitors should return visitor stats."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/visitors", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields exist
        required_fields = ["totalUnique", "today", "yesterday", "thisWeek", "prevWeek", "thisMonth", "prevMonth"]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"
            assert isinstance(data[field], int), f"{field} should be an integer"
        
        print(f"PASS: GET /api/admin/visitors returns all stats: {data}")
    
    def test_admin_visitor_log_returns_entries(self, admin_token):
        """GET /api/admin/visitor-log should return log entries."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/visitor-log", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        assert "log" in data
        assert isinstance(data["log"], list)
        
        # If there are entries, check their structure
        if len(data["log"]) > 0:
            entry = data["log"][0]
            assert "date" in entry
            assert "uniqueVisitors" in entry
            assert "totalHits" in entry
            print(f"PASS: Visitor log has {len(data['log'])} entries, first: {entry}")
        else:
            print("PASS: Visitor log endpoint returns empty log (expected if no visits tracked)")


class TestFreeShipping:
    """Test free shipping logic in order creation."""
    
    def test_order_with_subtotal_200_gets_free_shipping(self):
        """POST /api/orders with subtotal >= $200 should have $0 shipping."""
        order_data = {
            "customer": {
                "email": f"test_freeship_{uuid.uuid4().hex[:8]}@test.com",
                "firstName": "Test",
                "lastName": "FreeShip",
                "phone": "555-555-5555"
            },
            "shippingAddress": {
                "address": "123 Test St",
                "city": "Test City",
                "state": "Florida",
                "zipCode": "12345"
            },
            "items": [
                {"productId": "1", "name": "TEST Product", "dosage": "10mg", "price": 250, "quantity": 1}
            ],
            "subtotal": 250
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200
        
        result = response.json()
        assert result.get("success") == True
        order_id = result.get("orderId")
        
        # Fetch the order to verify shipping cost
        order_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert order_response.status_code == 200
        order = order_response.json()
        
        # Verify shipping cost is 0 (free)
        assert order.get("shippingCost") == 0, f"Expected shippingCost=0 for $250 subtotal, got {order.get('shippingCost')}"
        print(f"PASS: Order {order_id} with $250 subtotal has FREE shipping (shippingCost=0)")
    
    def test_order_with_subtotal_under_200_has_shipping(self):
        """POST /api/orders with subtotal < $200 should have $15 shipping."""
        order_data = {
            "customer": {
                "email": f"test_paidship_{uuid.uuid4().hex[:8]}@test.com",
                "firstName": "Test",
                "lastName": "PaidShip",
                "phone": "555-555-5556"
            },
            "shippingAddress": {
                "address": "456 Test Ave",
                "city": "Test Town",
                "state": "Texas",
                "zipCode": "54321"
            },
            "items": [
                {"productId": "2", "name": "TEST Product Small", "dosage": "5mg", "price": 50, "quantity": 1}
            ],
            "subtotal": 50
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200
        
        result = response.json()
        order_id = result.get("orderId")
        
        # Fetch the order to verify shipping cost
        order_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert order_response.status_code == 200
        order = order_response.json()
        
        # Verify shipping cost is 15
        assert order.get("shippingCost") == 15, f"Expected shippingCost=15 for $50 subtotal, got {order.get('shippingCost')}"
        print(f"PASS: Order {order_id} with $50 subtotal has $15 shipping")
    
    def test_order_exactly_200_gets_free_shipping(self):
        """POST /api/orders with subtotal = $200 exactly should have $0 shipping."""
        order_data = {
            "customer": {
                "email": f"test_exact200_{uuid.uuid4().hex[:8]}@test.com",
                "firstName": "Test",
                "lastName": "Exact200",
                "phone": "555-555-5557"
            },
            "shippingAddress": {
                "address": "789 Test Blvd",
                "city": "Test Village",
                "state": "California",
                "zipCode": "90210"
            },
            "items": [
                {"productId": "3", "name": "TEST Product Exact", "dosage": "20mg", "price": 200, "quantity": 1}
            ],
            "subtotal": 200
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200
        
        result = response.json()
        order_id = result.get("orderId")
        
        # Fetch the order to verify shipping cost
        order_response = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert order_response.status_code == 200
        order = order_response.json()
        
        # Verify shipping cost is 0 (free) at exactly $200
        assert order.get("shippingCost") == 0, f"Expected shippingCost=0 for $200 subtotal, got {order.get('shippingCost')}"
        print(f"PASS: Order {order_id} with exactly $200 subtotal has FREE shipping")


class TestLoginErrorMessage:
    """Test login error message handling."""
    
    def test_wrong_password_returns_proper_error(self):
        """POST /api/auth/login with wrong password should return clear error."""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test@test.com",
            "password": "wrongpass"
        })
        
        # Should return 401 Unauthorized
        assert response.status_code == 401
        
        data = response.json()
        # Should contain "Invalid" or error detail, NOT a JSON parse error
        detail = data.get("detail", "")
        assert "Invalid" in detail or "wrong" in detail.lower() or "email" in detail.lower(), \
            f"Expected 'Invalid email or wrong password' style error, got: {detail}"
        
        # Ensure it's NOT a JSON parse error or technical error
        assert "JSON" not in detail.upper()
        assert "parse" not in detail.lower()
        
        print(f"PASS: Login error message is user-friendly: {detail}")
    
    def test_nonexistent_email_returns_proper_error(self):
        """POST /api/auth/login with non-existent email should return clear error."""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": f"nonexistent_{uuid.uuid4().hex[:8]}@test.com",
            "password": "anypassword"
        })
        
        assert response.status_code == 401
        data = response.json()
        detail = data.get("detail", "")
        
        # Should be a user-friendly message
        assert len(detail) > 0
        assert "JSON" not in detail.upper()
        
        print(f"PASS: Non-existent email error is user-friendly: {detail}")


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
