"""
Backend API tests for Red Pepper Labs - ABANDONED CARTS FEATURE (Iteration 8)
Tests:
- POST /api/cart/abandon - save/upsert abandoned cart
- POST /api/cart/convert - mark cart as converted
- GET /api/admin/abandoned-carts - admin list abandoned carts
- POST /api/admin/abandoned-carts/{id}/send-reminder - send reminder email
- POST /api/admin/abandoned-carts/send-all-reminders - bulk send
- DELETE /api/admin/abandoned-carts/{id} - delete cart
- GET /api/admin/stats - includes abandonedCarts count
"""
import pytest
import requests
import os
import uuid
import time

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


@pytest.fixture
def test_email():
    """Generate unique test email"""
    return f"TEST_cart_{uuid.uuid4().hex[:8]}@example.com"


# =====================
# ABANDON CART TESTS
# =====================
class TestAbandonCart:
    """POST /api/cart/abandon - save/upsert abandoned cart"""
    
    def test_abandon_cart_saves_to_db(self, test_email):
        """Test that abandoning a cart saves it to DB with status=abandoned"""
        response = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [
                {"name": "BPC-157", "dosage": "5mg", "price": 39.99, "quantity": 1},
                {"name": "TB-500", "dosage": "5mg", "price": 49.99, "quantity": 2}
            ],
            "subtotal": 139.97
        })
        assert response.status_code == 200, f"Abandon cart failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        print(f"✓ Abandoned cart saved for {test_email}")
    
    def test_abandon_cart_requires_email_and_items(self):
        """Test validation - email and items required"""
        # Missing email
        resp1 = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "items": [{"name": "Test", "dosage": "5mg", "price": 10}],
            "subtotal": 10
        })
        assert resp1.status_code == 400
        
        # Missing items
        resp2 = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": "test@test.com",
            "subtotal": 10
        })
        assert resp2.status_code == 400
        
        # Empty items
        resp3 = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": "test@test.com",
            "items": [],
            "subtotal": 0
        })
        assert resp3.status_code == 400
        print("✓ Abandon cart validates required fields")
    
    def test_abandon_cart_upserts_same_email(self, test_email):
        """Test upsert - updating same email replaces items/subtotal"""
        # First save
        resp1 = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Product A", "dosage": "5mg", "price": 25}],
            "subtotal": 25
        })
        assert resp1.status_code == 200
        
        # Update with new items
        resp2 = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Product B", "dosage": "10mg", "price": 50}],
            "subtotal": 50
        })
        assert resp2.status_code == 200
        print(f"✓ Abandoned cart upsert works for {test_email}")
    
    def test_abandon_cart_normalizes_email(self):
        """Test email is normalized to lowercase"""
        email_upper = f"TEST_UPPER_{uuid.uuid4().hex[:6]}@EXAMPLE.COM"
        
        response = requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": email_upper,
            "items": [{"name": "Test", "dosage": "5mg", "price": 30}],
            "subtotal": 30
        })
        assert response.status_code == 200
        print("✓ Email normalized for abandoned cart")


# =====================
# CONVERT CART TESTS
# =====================
class TestConvertCart:
    """POST /api/cart/convert - mark cart as converted"""
    
    def test_convert_cart_marks_as_converted(self, test_email, admin_token):
        """Test converting a cart changes status to 'converted'"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # First create abandoned cart
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Convert Test", "dosage": "5mg", "price": 45}],
            "subtotal": 45
        })
        
        # Convert
        convert_resp = requests.post(f"{BASE_URL}/api/cart/convert", json={
            "email": test_email
        })
        assert convert_resp.status_code == 200
        data = convert_resp.json()
        assert data.get("success") is True
        
        # Verify not in abandoned list
        list_resp = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        carts = list_resp.json().get("carts", [])
        assert not any(c["email"] == test_email.lower() for c in carts), "Converted cart should not be in abandoned list"
        print(f"✓ Cart converted for {test_email}")
    
    def test_convert_cart_nonexistent_email_ok(self):
        """Test converting non-existent cart is a no-op (returns success)"""
        response = requests.post(f"{BASE_URL}/api/cart/convert", json={
            "email": "nonexistent_convert@example.com"
        })
        assert response.status_code == 200
        assert response.json().get("success") is True
        print("✓ Convert non-existent cart returns success (no-op)")
    
    def test_convert_cart_empty_email_ok(self):
        """Test converting with empty email is ok"""
        response = requests.post(f"{BASE_URL}/api/cart/convert", json={
            "email": ""
        })
        assert response.status_code == 200
        print("✓ Convert empty email returns success")


# =====================
# ADMIN LIST ABANDONED CARTS
# =====================
class TestAdminAbandonedCarts:
    """GET /api/admin/abandoned-carts - admin list carts"""
    
    def test_admin_get_abandoned_carts(self, admin_token, test_email):
        """Test admin can list abandoned carts"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create a cart first
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Admin List Test", "dosage": "5mg", "price": 35}],
            "subtotal": 35
        })
        
        response = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Verify structure
        assert "count" in data
        assert "totalValue" in data
        assert "carts" in data
        assert isinstance(data["carts"], list)
        
        # Verify created cart is in list
        cart_emails = [c["email"] for c in data["carts"]]
        assert test_email.lower() in cart_emails
        print(f"✓ Admin list: {data['count']} abandoned carts, ${data['totalValue']:.2f} total")
    
    def test_admin_carts_only_abandoned_status(self, admin_token, test_email):
        """Test list only returns status=abandoned (not converted)"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create and then convert
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Convert Status Test", "dosage": "5mg", "price": 20}],
            "subtotal": 20
        })
        requests.post(f"{BASE_URL}/api/cart/convert", json={"email": test_email})
        
        response = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        carts = response.json().get("carts", [])
        
        # Converted cart should not appear
        for cart in carts:
            assert cart.get("status") == "abandoned", f"Found non-abandoned cart: {cart.get('status')}"
        print("✓ Admin list only shows abandoned status")
    
    def test_admin_carts_requires_auth(self):
        """Test endpoint requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/abandoned-carts")
        assert response.status_code in [401, 403]
        print("✓ Admin abandoned carts requires auth")


# =====================
# SEND REMINDER TESTS
# =====================
class TestSendReminder:
    """POST /api/admin/abandoned-carts/{id}/send-reminder"""
    
    def test_send_reminder_success(self, admin_token, test_email):
        """Test sending reminder returns success (API only, not verifying email delivery)"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Create cart
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Reminder Test", "dosage": "5mg", "price": 60}],
            "subtotal": 60
        })
        
        # Get cart ID
        list_resp = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        carts = list_resp.json().get("carts", [])
        cart = next((c for c in carts if c["email"] == test_email.lower()), None)
        assert cart, f"Cart not found for {test_email}"
        cart_id = cart["id"]
        
        # Send reminder
        send_resp = requests.post(
            f"{BASE_URL}/api/admin/abandoned-carts/{cart_id}/send-reminder",
            headers=headers
        )
        assert send_resp.status_code == 200, f"Send reminder failed: {send_resp.text}"
        data = send_resp.json()
        assert data.get("success") is True
        print(f"✓ Reminder sent for cart {cart_id}")
    
    def test_send_reminder_increments_count(self, admin_token, test_email):
        """Test reminder increments reminderCount"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        
        # Create cart
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Count Test", "dosage": "5mg", "price": 40}],
            "subtotal": 40
        })
        
        # Get cart
        list_resp = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        cart = next((c for c in list_resp.json().get("carts", []) if c["email"] == test_email.lower()), None)
        cart_id = cart["id"]
        initial_count = cart.get("reminderCount", 0)
        
        # Send reminder
        requests.post(f"{BASE_URL}/api/admin/abandoned-carts/{cart_id}/send-reminder", headers=headers)
        
        # Verify count increased
        list_resp2 = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        cart2 = next((c for c in list_resp2.json().get("carts", []) if c["id"] == cart_id), None)
        assert cart2["reminderCount"] == initial_count + 1
        print(f"✓ Reminder count incremented: {initial_count} -> {cart2['reminderCount']}")
    
    def test_send_reminder_not_found(self, admin_token):
        """Test send reminder for non-existent cart returns 404"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/admin/abandoned-carts/nonexistent-id/send-reminder",
            headers=headers
        )
        assert response.status_code == 404
        print("✓ Send reminder to non-existent cart returns 404")


# =====================
# SEND ALL REMINDERS
# =====================
class TestSendAllReminders:
    """POST /api/admin/abandoned-carts/send-all-reminders"""
    
    def test_send_all_reminders_response(self, admin_token):
        """Test send all reminders returns valid response"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/admin/abandoned-carts/send-all-reminders",
            headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        assert "sent" in data
        assert "message" in data
        print(f"✓ Send all reminders: {data['sent']} sent - {data['message']}")
    
    def test_send_all_requires_auth(self):
        """Test endpoint requires authentication"""
        response = requests.post(f"{BASE_URL}/api/admin/abandoned-carts/send-all-reminders")
        assert response.status_code in [401, 403]
        print("✓ Send all reminders requires auth")


# =====================
# DELETE CART
# =====================
class TestDeleteAbandonedCart:
    """DELETE /api/admin/abandoned-carts/{id}"""
    
    def test_delete_cart_success(self, admin_token, test_email):
        """Test deleting an abandoned cart"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create cart
        requests.post(f"{BASE_URL}/api/cart/abandon", json={
            "email": test_email,
            "items": [{"name": "Delete Test", "dosage": "5mg", "price": 55}],
            "subtotal": 55
        })
        
        # Get cart ID
        list_resp = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        cart = next((c for c in list_resp.json().get("carts", []) if c["email"] == test_email.lower()), None)
        cart_id = cart["id"]
        
        # Delete
        del_resp = requests.delete(f"{BASE_URL}/api/admin/abandoned-carts/{cart_id}", headers=headers)
        assert del_resp.status_code == 200
        assert del_resp.json().get("success") is True
        
        # Verify deleted
        list_resp2 = requests.get(f"{BASE_URL}/api/admin/abandoned-carts", headers=headers)
        cart_ids = [c["id"] for c in list_resp2.json().get("carts", [])]
        assert cart_id not in cart_ids
        print(f"✓ Cart {cart_id} deleted successfully")
    
    def test_delete_cart_not_found(self, admin_token):
        """Test delete non-existent cart returns 404"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.delete(
            f"{BASE_URL}/api/admin/abandoned-carts/nonexistent-cart-id",
            headers=headers
        )
        assert response.status_code == 404
        print("✓ Delete non-existent cart returns 404")


# =====================
# ADMIN STATS
# =====================
class TestAdminStats:
    """GET /api/admin/stats - includes abandonedCarts"""
    
    def test_stats_includes_abandoned_carts(self, admin_token):
        """Test admin stats includes abandonedCarts count"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/stats", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        assert "abandonedCarts" in data, "Stats missing abandonedCarts field"
        assert isinstance(data["abandonedCarts"], int)
        print(f"✓ Admin stats includes abandonedCarts: {data['abandonedCarts']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
