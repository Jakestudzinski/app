"""
Backend API tests for Red Pepper Labs - Customer Auth, Referrals & Webhooks
Tests:
- Customer registration (POST /api/auth/register)
- Customer login (POST /api/auth/login)
- Customer profile (GET/PATCH /api/auth/me)
- Customer orders (GET /api/auth/orders)
- Customer addresses (POST/DELETE /api/auth/addresses)
- Referral program status (GET /api/referral-program/status)
- Admin referral toggle (POST /api/admin/referral-program/toggle)
- Admin referrals list (GET /api/admin/referrals)
- Admin referral logs (GET /api/admin/referral-logs)
- Admin process rewards (POST /api/admin/referrals/process-rewards)
- WooCommerce webhook (POST /api/webhooks/woocommerce)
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


@pytest.fixture(scope="module")
def test_customer_email():
    """Generate unique test customer email"""
    return f"TEST_customer_{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture(scope="module")
def customer_credentials(test_customer_email):
    """Register a test customer and return credentials"""
    email = test_customer_email
    password = "TestPass123!"
    
    response = requests.post(f"{BASE_URL}/api/auth/register", json={
        "email": email,
        "password": password,
        "firstName": "Test",
        "lastName": "Customer"
    })
    
    if response.status_code == 200:
        data = response.json()
        return {"email": email, "password": password, "token": data.get("token")}
    elif response.status_code == 400 and "already exists" in response.json().get("detail", ""):
        # If customer already exists, login
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": email,
            "password": password
        })
        if login_resp.status_code == 200:
            return {"email": email, "password": password, "token": login_resp.json().get("token")}
    
    pytest.skip(f"Could not create/login test customer: {response.text}")


# =====================
# CUSTOMER REGISTRATION TESTS
# =====================
class TestCustomerRegistration:
    """Customer registration at POST /api/auth/register"""
    
    def test_register_new_customer(self):
        """Test registering a new customer"""
        email = f"TEST_newcust_{uuid.uuid4().hex[:8]}@example.com"
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email,
            "password": "SecurePass123!",
            "firstName": "New",
            "lastName": "Customer"
        })
        assert response.status_code == 200, f"Registration failed: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert "token" in data, "Missing token in response"
        assert "email" in data, "Missing email in response"
        assert "firstName" in data, "Missing firstName in response"
        assert "lastName" in data, "Missing lastName in response"
        
        # Verify values
        assert data["email"] == email.lower()
        assert data["firstName"] == "New"
        assert data["lastName"] == "Customer"
        assert len(data["token"]) > 20  # JWT should be long
        print(f"✓ Customer registered: {email}")
    
    def test_register_duplicate_email_rejected(self, customer_credentials):
        """Test registration with existing email is rejected"""
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": customer_credentials["email"],
            "password": "AnotherPass123!",
            "firstName": "Duplicate",
            "lastName": "Test"
        })
        assert response.status_code == 400, f"Expected 400 for duplicate email, got {response.status_code}"
        data = response.json()
        assert "already exists" in data.get("detail", "").lower()
        print("✓ Duplicate email registration rejected")
    
    def test_register_normalizes_email(self):
        """Test email is normalized to lowercase"""
        email = f"TEST_UPPER_{uuid.uuid4().hex[:8]}@EXAMPLE.COM"
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": email,
            "password": "Pass123!",
            "firstName": "Upper",
            "lastName": "Case"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == email.lower()
        print("✓ Email normalized to lowercase")


# =====================
# CUSTOMER LOGIN TESTS
# =====================
class TestCustomerLogin:
    """Customer login at POST /api/auth/login"""
    
    def test_login_success(self, customer_credentials):
        """Test successful customer login"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": customer_credentials["email"],
            "password": customer_credentials["password"]
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert "token" in data
        assert "email" in data
        assert "firstName" in data
        assert "lastName" in data
        
        # Verify values
        assert data["email"] == customer_credentials["email"].lower()
        assert len(data["token"]) > 20
        print(f"✓ Customer logged in: {customer_credentials['email']}")
    
    def test_login_invalid_email(self):
        """Test login with non-existent email"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "WrongPass123!"
        })
        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data.get("detail", "").lower()
        print("✓ Invalid email login rejected")
    
    def test_login_wrong_password(self, customer_credentials):
        """Test login with wrong password"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": customer_credentials["email"],
            "password": "WrongPassword123!"
        })
        assert response.status_code == 401
        print("✓ Wrong password login rejected")
    
    def test_login_email_case_insensitive(self, customer_credentials):
        """Test login works with different email case"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": customer_credentials["email"].upper(),
            "password": customer_credentials["password"]
        })
        assert response.status_code == 200
        print("✓ Email login is case-insensitive")


# =====================
# CUSTOMER PROFILE TESTS
# =====================
class TestCustomerProfile:
    """Customer profile at GET/PATCH /api/auth/me"""
    
    def test_get_profile(self, customer_credentials):
        """Test getting customer profile"""
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {customer_credentials['token']}"
        })
        assert response.status_code == 200, f"Get profile failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "email" in data
        assert "firstName" in data
        assert "lastName" in data
        assert "addresses" in data
        assert "createdAt" in data
        
        # Should NOT include password hash
        assert "passwordHash" not in data
        print(f"✓ Profile retrieved for: {data['email']}")
    
    def test_get_profile_requires_auth(self):
        """Test profile requires authentication"""
        response = requests.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code in [401, 403]
        print("✓ Profile requires auth")
    
    def test_get_profile_invalid_token(self):
        """Test profile with invalid token"""
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": "Bearer invalid_token_12345"
        })
        assert response.status_code == 401
        print("✓ Invalid token rejected")
    
    def test_update_profile(self, customer_credentials):
        """Test updating customer profile"""
        # Update first name and phone
        response = requests.patch(f"{BASE_URL}/api/auth/me", 
            headers={
                "Authorization": f"Bearer {customer_credentials['token']}",
                "Content-Type": "application/json"
            },
            json={
                "firstName": "Updated",
                "phone": "555-123-4567"
            }
        )
        assert response.status_code == 200, f"Update failed: {response.text}"
        data = response.json()
        
        # Verify updates
        assert data["firstName"] == "Updated"
        assert data["phone"] == "555-123-4567"
        print("✓ Profile updated successfully")
        
        # GET to verify persistence
        get_resp = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {customer_credentials['token']}"
        })
        assert get_resp.status_code == 200
        get_data = get_resp.json()
        assert get_data["firstName"] == "Updated"
        assert get_data["phone"] == "555-123-4567"
        print("✓ Profile update persisted")


# =====================
# CUSTOMER ORDERS TESTS
# =====================
class TestCustomerOrders:
    """Customer orders at GET /api/auth/orders"""
    
    def test_get_orders(self, customer_credentials):
        """Test getting customer orders"""
        response = requests.get(f"{BASE_URL}/api/auth/orders", headers={
            "Authorization": f"Bearer {customer_credentials['token']}"
        })
        assert response.status_code == 200, f"Get orders failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "orders" in data
        assert isinstance(data["orders"], list)
        print(f"✓ Orders retrieved: {len(data['orders'])} orders")
    
    def test_get_orders_requires_auth(self):
        """Test orders requires authentication"""
        response = requests.get(f"{BASE_URL}/api/auth/orders")
        assert response.status_code in [401, 403]
        print("✓ Orders requires auth")


# =====================
# CUSTOMER ADDRESSES TESTS
# =====================
class TestCustomerAddresses:
    """Customer addresses at POST/DELETE /api/auth/addresses"""
    
    def test_add_address(self, customer_credentials):
        """Test adding customer address"""
        response = requests.post(f"{BASE_URL}/api/auth/addresses",
            headers={
                "Authorization": f"Bearer {customer_credentials['token']}",
                "Content-Type": "application/json"
            },
            json={
                "label": "TEST_Lab",
                "address": "123 Test Lab St",
                "city": "Test City",
                "state": "TX",
                "zipCode": "12345"
            }
        )
        assert response.status_code == 200, f"Add address failed: {response.text}"
        data = response.json()
        
        # Verify response
        assert data.get("success") is True
        assert "address" in data
        assert "id" in data["address"]
        print(f"✓ Address added: {data['address']['id']}")
        
        return data["address"]["id"]
    
    def test_delete_address(self, customer_credentials):
        """Test deleting customer address"""
        # First add an address
        add_resp = requests.post(f"{BASE_URL}/api/auth/addresses",
            headers={
                "Authorization": f"Bearer {customer_credentials['token']}",
                "Content-Type": "application/json"
            },
            json={
                "label": "TEST_ToDelete",
                "address": "999 Delete St",
                "city": "Gone City",
                "state": "CA",
                "zipCode": "99999"
            }
        )
        address_id = add_resp.json()["address"]["id"]
        
        # Delete the address
        del_resp = requests.delete(f"{BASE_URL}/api/auth/addresses/{address_id}",
            headers={"Authorization": f"Bearer {customer_credentials['token']}"}
        )
        assert del_resp.status_code == 200
        data = del_resp.json()
        assert data.get("success") is True
        print(f"✓ Address deleted: {address_id}")
        
        # Verify deletion via profile
        profile_resp = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {customer_credentials['token']}"
        })
        addresses = profile_resp.json().get("addresses", [])
        assert not any(a.get("id") == address_id for a in addresses)
        print("✓ Address deletion verified")
    
    def test_add_address_requires_auth(self):
        """Test adding address requires authentication"""
        response = requests.post(f"{BASE_URL}/api/auth/addresses", json={
            "label": "Test",
            "address": "123 Test St",
            "city": "Test",
            "state": "TX",
            "zipCode": "12345"
        })
        assert response.status_code in [401, 403, 422]  # 422 if missing auth header
        print("✓ Add address requires auth")


# =====================
# REFERRAL PROGRAM STATUS TESTS
# =====================
class TestReferralProgramStatus:
    """Referral program status at GET /api/referral-program/status"""
    
    def test_get_referral_status(self):
        """Test getting referral program status (public endpoint)"""
        response = requests.get(f"{BASE_URL}/api/referral-program/status")
        assert response.status_code == 200, f"Status failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "enabled" in data
        assert isinstance(data["enabled"], bool)
        print(f"✓ Referral status: enabled={data['enabled']}")


# =====================
# ADMIN REFERRAL TOGGLE TESTS
# =====================
class TestAdminReferralToggle:
    """Admin referral toggle at POST /api/admin/referral-program/toggle"""
    
    def test_toggle_referral_program(self, admin_token):
        """Test toggling referral program on/off"""
        headers = {
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        }
        
        # Get current status
        status_resp = requests.get(f"{BASE_URL}/api/referral-program/status")
        current_enabled = status_resp.json().get("enabled", False)
        
        # Toggle to opposite state
        new_enabled = not current_enabled
        toggle_resp = requests.post(f"{BASE_URL}/api/admin/referral-program/toggle",
            headers=headers,
            json={"enabled": new_enabled, "notifySubscribers": False}
        )
        assert toggle_resp.status_code == 200, f"Toggle failed: {toggle_resp.text}"
        data = toggle_resp.json()
        
        assert data.get("success") is True
        assert data.get("enabled") == new_enabled
        print(f"✓ Referral program toggled to: enabled={new_enabled}")
        
        # Verify via public status endpoint
        verify_resp = requests.get(f"{BASE_URL}/api/referral-program/status")
        assert verify_resp.json().get("enabled") == new_enabled
        print("✓ Toggle persisted")
        
        # Toggle back to original state
        requests.post(f"{BASE_URL}/api/admin/referral-program/toggle",
            headers=headers,
            json={"enabled": current_enabled, "notifySubscribers": False}
        )
    
    def test_toggle_requires_auth(self):
        """Test toggle requires admin auth"""
        response = requests.post(f"{BASE_URL}/api/admin/referral-program/toggle",
            json={"enabled": True}
        )
        assert response.status_code in [401, 403]
        print("✓ Toggle requires admin auth")


# =====================
# ADMIN GET REFERRALS TESTS
# =====================
class TestAdminGetReferrals:
    """Admin get referrals at GET /api/admin/referrals"""
    
    def test_get_referrals(self, admin_token):
        """Test getting all referrals"""
        response = requests.get(f"{BASE_URL}/api/admin/referrals", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Get referrals failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "count" in data
        assert "referrals" in data
        assert isinstance(data["referrals"], list)
        print(f"✓ Referrals retrieved: {data['count']} referrals")
    
    def test_get_referrals_requires_auth(self):
        """Test get referrals requires admin auth"""
        response = requests.get(f"{BASE_URL}/api/admin/referrals")
        assert response.status_code in [401, 403]
        print("✓ Get referrals requires admin auth")


# =====================
# ADMIN GET REFERRAL LOGS TESTS
# =====================
class TestAdminReferralLogs:
    """Admin get referral logs at GET /api/admin/referral-logs"""
    
    def test_get_referral_logs(self, admin_token):
        """Test getting referral logs"""
        response = requests.get(f"{BASE_URL}/api/admin/referral-logs", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Get logs failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert "logs" in data
        assert isinstance(data["logs"], list)
        print(f"✓ Referral logs retrieved: {len(data['logs'])} logs")
    
    def test_get_logs_requires_auth(self):
        """Test get logs requires admin auth"""
        response = requests.get(f"{BASE_URL}/api/admin/referral-logs")
        assert response.status_code in [401, 403]
        print("✓ Get referral logs requires admin auth")


# =====================
# ADMIN PROCESS REWARDS TESTS
# =====================
class TestAdminProcessRewards:
    """Admin process rewards at POST /api/admin/referrals/process-rewards"""
    
    def test_process_rewards(self, admin_token):
        """Test processing referral rewards"""
        response = requests.post(f"{BASE_URL}/api/admin/referrals/process-rewards", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200, f"Process rewards failed: {response.text}"
        data = response.json()
        
        # Verify structure
        assert data.get("success") is True
        assert "issued" in data
        assert isinstance(data["issued"], int)
        print(f"✓ Process rewards: issued={data['issued']}")
    
    def test_process_rewards_requires_auth(self):
        """Test process rewards requires admin auth"""
        response = requests.post(f"{BASE_URL}/api/admin/referrals/process-rewards")
        assert response.status_code in [401, 403]
        print("✓ Process rewards requires admin auth")


# =====================
# WOOCOMMERCE WEBHOOK TESTS
# =====================
class TestWooCommerceWebhook:
    """WooCommerce webhook at POST /api/webhooks/woocommerce"""
    
    def test_webhook_ping_empty_body(self):
        """Test webhook accepts empty body (WC ping)"""
        response = requests.post(f"{BASE_URL}/api/webhooks/woocommerce",
            headers={"Content-Type": "application/json"}
        )
        # Empty body might not parse as JSON, but should return 200
        assert response.status_code == 200, f"Webhook ping failed: {response.status_code}"
        data = response.json()
        assert data.get("success") is True
        print("✓ Webhook accepts empty body (ping)")
    
    def test_webhook_with_billing_info(self):
        """Test webhook accepts JSON body with billing info"""
        response = requests.post(f"{BASE_URL}/api/webhooks/woocommerce",
            headers={"Content-Type": "application/json"},
            json={
                "id": 12345,
                "status": "completed",
                "billing": {
                    "email": "test_wc@example.com",
                    "first_name": "WC",
                    "last_name": "Customer"
                },
                "total": "99.99"
            }
        )
        assert response.status_code == 200, f"Webhook with body failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        print("✓ Webhook accepts JSON body with billing info")
    
    def test_webhook_invalid_json(self):
        """Test webhook handles invalid JSON gracefully"""
        response = requests.post(f"{BASE_URL}/api/webhooks/woocommerce",
            headers={"Content-Type": "application/json"},
            data="not valid json"
        )
        # Should still return 200 as ping (can't parse as JSON)
        assert response.status_code == 200
        print("✓ Webhook handles invalid JSON gracefully")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
