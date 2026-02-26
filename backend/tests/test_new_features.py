"""
Backend API tests for Red Pepper Labs - NEW FEATURES (Iteration 7)
Tests:
- Admin analytics endpoint (top products, daily stats, status breakdown)
- Admin orders search & date filters
- Email blast (send, history, templates)
- Promo codes (create, validate, list, deactivate)
- Order tracking/lookup
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"


@pytest.fixture(scope="module")
def admin_token():
    """Get admin token for authenticated tests"""
    response = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    if response.status_code != 200:
        pytest.skip("Admin login failed - skipping authenticated tests")
    return response.json()["token"]


# =====================
# ANALYTICS TESTS
# =====================
class TestAdminAnalytics:
    """Admin analytics endpoint - top products, daily stats, status breakdown"""
    
    def test_get_analytics(self, admin_token):
        """Test /api/admin/analytics returns all analytics data"""
        response = requests.get(f"{BASE_URL}/api/admin/analytics", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Analytics failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "topProducts" in data, "Missing topProducts"
        assert "dailyStats" in data, "Missing dailyStats"
        assert "statusBreakdown" in data, "Missing statusBreakdown"
        
        # Verify types
        assert isinstance(data["topProducts"], list)
        assert isinstance(data["dailyStats"], list)
        assert isinstance(data["statusBreakdown"], dict)
        
        print(f"✓ Analytics: {len(data['topProducts'])} products, {len(data['dailyStats'])} days, status: {data['statusBreakdown']}")
    
    def test_analytics_requires_auth(self):
        """Analytics requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/analytics")
        assert response.status_code in [401, 403]
        print("✓ Analytics endpoint requires auth")


# =====================
# ORDERS SEARCH & FILTERS
# =====================
class TestOrdersSearchFilter:
    """Admin orders search and date filter functionality"""
    
    def test_orders_search(self, admin_token):
        """Test orders search by ID, name, email"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Test search parameter
        response = requests.get(f"{BASE_URL}/api/admin/orders?search=test", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "orders" in data
        assert "count" in data
        print(f"✓ Orders search returned {data['count']} results")
    
    def test_orders_status_filter(self, admin_token):
        """Test orders filter by status"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/orders?status=pending", headers=headers)
        assert response.status_code == 200
        data = response.json()
        # All returned orders should have pending status
        for order in data.get("orders", []):
            assert order.get("status") == "pending", f"Expected pending, got {order.get('status')}"
        print(f"✓ Orders status filter: {data['count']} pending orders")
    
    def test_orders_date_filter(self, admin_token):
        """Test orders filter by date range"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Test with date from
        response = requests.get(f"{BASE_URL}/api/admin/orders?dateFrom=2025-01-01", headers=headers)
        assert response.status_code == 200
        data = response.json()
        print(f"✓ Orders date filter: {data['count']} orders from 2025-01-01")
    
    def test_orders_combined_filters(self, admin_token):
        """Test orders with multiple filters"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(
            f"{BASE_URL}/api/admin/orders?search=RPL&status=pending&dateFrom=2025-01-01",
            headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        print(f"✓ Orders combined filters: {data['count']} orders")


# =====================
# EMAIL BLAST TESTS
# =====================
class TestEmailBlast:
    """Email blast functionality - send, history, templates"""
    
    def test_email_blast_history(self, admin_token):
        """Test get email blast history"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/email-blasts", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "blasts" in data
        assert isinstance(data["blasts"], list)
        print(f"✓ Email blast history: {len(data['blasts'])} blasts")
    
    def test_email_templates_crud(self, admin_token):
        """Test email templates - create, list, delete"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Create template
        template_name = f"TEST_Template_{uuid.uuid4().hex[:6]}"
        create_resp = requests.post(f"{BASE_URL}/api/admin/email-templates", headers=headers, json={
            "name": template_name,
            "subject": "Test Subject",
            "htmlBody": "<h1>Test</h1>"
        })
        assert create_resp.status_code == 200, f"Create template failed: {create_resp.text}"
        create_data = create_resp.json()
        assert create_data.get("success") is True
        template_id = create_data.get("id")
        print(f"✓ Template created: {template_id}")
        
        # List templates
        list_resp = requests.get(f"{BASE_URL}/api/admin/email-templates", headers=headers)
        assert list_resp.status_code == 200
        templates = list_resp.json().get("templates", [])
        assert any(t.get("name") == template_name for t in templates)
        print(f"✓ Templates list: {len(templates)} templates")
        
        # Delete template
        del_resp = requests.delete(f"{BASE_URL}/api/admin/email-templates/{template_id}", headers=headers)
        assert del_resp.status_code == 200
        print(f"✓ Template deleted: {template_id}")
    
    def test_email_blast_requires_auth(self):
        """Email blast endpoints require authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/email-blasts")
        assert response.status_code in [401, 403]
        print("✓ Email blast requires auth")


# =====================
# PROMO CODES TESTS
# =====================
class TestPromoCodes:
    """Promo code CRUD and validation"""
    
    def test_list_promo_codes(self, admin_token):
        """Test get promo codes list"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/promo-codes", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "codes" in data
        assert isinstance(data["codes"], list)
        print(f"✓ Promo codes list: {len(data['codes'])} codes")
    
    def test_create_promo_code(self, admin_token):
        """Test create promo code"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        code = f"TEST{uuid.uuid4().hex[:4].upper()}"
        response = requests.post(f"{BASE_URL}/api/admin/promo-codes", headers=headers, json={
            "code": code,
            "discountType": "percentage",
            "discountValue": 10,
            "minOrder": 25,
            "maxUses": 5
        })
        assert response.status_code == 200, f"Create promo failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "id" in data
        print(f"✓ Promo code created: {code}")
        return data["id"]
    
    def test_promo_code_duplicate_rejected(self, admin_token):
        """Test cannot create duplicate promo code"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # LAUNCH20 should already exist
        response = requests.post(f"{BASE_URL}/api/admin/promo-codes", headers=headers, json={
            "code": "LAUNCH20",
            "discountType": "percentage",
            "discountValue": 20,
            "minOrder": 50
        })
        assert response.status_code == 400
        print("✓ Duplicate promo code rejected")
    
    def test_validate_promo_code_launch20(self):
        """Test validate promo code LAUNCH20 - public endpoint"""
        response = requests.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "LAUNCH20",
            "subtotal": 100
        })
        assert response.status_code == 200, f"Validate failed: {response.text}"
        data = response.json()
        assert data.get("valid") is True
        assert data.get("discount") == 20  # 20% of 100
        assert data.get("code") == "LAUNCH20"
        print(f"✓ LAUNCH20 validates: discount=${data['discount']}")
    
    def test_validate_promo_code_min_order(self):
        """Test promo code with subtotal below minimum"""
        response = requests.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "LAUNCH20",
            "subtotal": 30  # Below $50 min
        })
        assert response.status_code == 400
        data = response.json()
        assert "Minimum order" in data.get("detail", "")
        print("✓ Promo code min order validated")
    
    def test_validate_invalid_promo_code(self):
        """Test validate with invalid code"""
        response = requests.post(f"{BASE_URL}/api/promo-codes/validate", json={
            "code": "INVALIDCODE123",
            "subtotal": 100
        })
        assert response.status_code == 404
        print("✓ Invalid promo code rejected")
    
    def test_deactivate_promo_code(self, admin_token):
        """Test deactivate promo code"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # First create a code to deactivate
        code = f"DEACT{uuid.uuid4().hex[:4].upper()}"
        create_resp = requests.post(f"{BASE_URL}/api/admin/promo-codes", headers=headers, json={
            "code": code,
            "discountType": "fixed",
            "discountValue": 5,
            "minOrder": 0
        })
        code_id = create_resp.json().get("id")
        
        # Deactivate
        del_resp = requests.delete(f"{BASE_URL}/api/admin/promo-codes/{code_id}", headers=headers)
        assert del_resp.status_code == 200
        print(f"✓ Promo code deactivated: {code}")


# =====================
# ORDER TRACKING/LOOKUP
# =====================
class TestOrderTracking:
    """Public order lookup functionality"""
    
    def test_order_lookup_not_found(self):
        """Test order lookup with non-existent order"""
        response = requests.post(f"{BASE_URL}/api/orders/lookup", json={
            "orderId": "RPL-NOTEXIST",
            "email": "test@example.com"
        })
        assert response.status_code == 404
        print("✓ Non-existent order returns 404")
    
    def test_order_lookup_wrong_email(self):
        """Test order lookup with wrong email"""
        # First create an order
        order_resp = requests.post(f"{BASE_URL}/api/orders", json={
            "customer": {
                "firstName": "Lookup",
                "lastName": "Test",
                "email": "lookup_test@example.com",
                "phone": "555-0000"
            },
            "shipping": {
                "address": "123 Lookup St",
                "city": "Test City",
                "state": "TX",
                "zipCode": "11111"
            },
            "items": [{"name": "Test Peptide", "dosage": "5mg", "quantity": 1, "price": 39.99}],
            "subtotal": 39.99,
            "total": 54.99
        })
        order_id = order_resp.json().get("orderId")
        
        # Lookup with wrong email
        response = requests.post(f"{BASE_URL}/api/orders/lookup", json={
            "orderId": order_id,
            "email": "wrong@email.com"
        })
        assert response.status_code == 404
        print("✓ Order lookup with wrong email returns 404")
    
    def test_order_lookup_success(self):
        """Test successful order lookup"""
        email = f"track_{uuid.uuid4().hex[:6]}@example.com"
        
        # Create order
        order_resp = requests.post(f"{BASE_URL}/api/orders", json={
            "customer": {
                "firstName": "Track",
                "lastName": "Test",
                "email": email,
                "phone": "555-1111"
            },
            "shipping": {
                "address": "456 Track Ave",
                "city": "Track Town",
                "state": "CA",
                "zipCode": "22222"
            },
            "items": [{"name": "BPC-157", "dosage": "10mg", "quantity": 2, "price": 54.99}],
            "subtotal": 109.98,
            "total": 124.98
        })
        order_id = order_resp.json().get("orderId")
        
        # Lookup with correct details
        lookup_resp = requests.post(f"{BASE_URL}/api/orders/lookup", json={
            "orderId": order_id,
            "email": email
        })
        assert lookup_resp.status_code == 200, f"Lookup failed: {lookup_resp.text}"
        data = lookup_resp.json()
        
        # Verify returned fields
        assert data.get("orderId") == order_id
        assert data.get("status") == "pending"
        assert "items" in data
        assert "total" in data
        assert "createdAt" in data
        print(f"✓ Order lookup success: {order_id}, status={data['status']}")


# =====================
# ORDER WITH PROMO CODE
# =====================
class TestOrderWithPromo:
    """Test order creation with promo code"""
    
    def test_create_order_with_promo(self):
        """Test creating order with LAUNCH20 promo"""
        email = f"promo_{uuid.uuid4().hex[:6]}@example.com"
        
        response = requests.post(f"{BASE_URL}/api/orders", json={
            "customer": {
                "firstName": "Promo",
                "lastName": "Test",
                "email": email,
                "phone": "555-2222"
            },
            "shipping": {
                "address": "789 Promo St",
                "city": "Discount City",
                "state": "NY",
                "zipCode": "33333"
            },
            "items": [{"name": "TB-500", "dosage": "5mg", "quantity": 1, "price": 79.99}],
            "subtotal": 79.99,
            "promoCode": "LAUNCH20"
        })
        assert response.status_code == 200, f"Order with promo failed: {response.text}"
        data = response.json()
        
        # Verify discount applied
        assert data.get("success") is True
        assert "discount" in data
        expected_discount = 79.99 * 0.20  # 20% off
        assert abs(data["discount"] - expected_discount) < 0.01, f"Expected ~{expected_discount}, got {data['discount']}"
        print(f"✓ Order with promo: discount=${data['discount']:.2f}, total=${data['total']:.2f}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
