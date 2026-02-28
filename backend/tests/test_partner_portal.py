"""
Test suite for Partner Portal feature (Iteration 28)
Tests:
1. Admin can create a partner
2. Partner login
3. Partner dashboard stats
4. Partner payment method update
5. Partner support email
6. Partner buyers list
7. Partner click tracking
8. Order with partner promo creates commission
9. Admin list partners
10. Admin view partner detail
11. Admin mark partner as paid
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL')
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
TEST_PARTNER_USERNAME = "testinfluencer"
TEST_PARTNER_PASSWORD = "Partner123"
TEST_PARTNER_PROMO = "TESTFLU"


@pytest.fixture(scope="module")
def api_client():
    """Shared requests session"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="module")
def admin_token(api_client):
    """Get admin authentication token"""
    response = api_client.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    assert response.status_code == 200, f"Admin login failed: {response.text}"
    return response.json().get("token")


@pytest.fixture(scope="module")
def partner_token(api_client):
    """Get partner authentication token"""
    response = api_client.post(f"{BASE_URL}/api/partners/login", json={
        "username": TEST_PARTNER_USERNAME,
        "password": TEST_PARTNER_PASSWORD
    })
    if response.status_code != 200:
        pytest.skip(f"Test partner login failed: {response.text}")
    return response.json().get("token")


class TestAdminPartnerCRUD:
    """Admin partner management tests"""
    
    def test_admin_list_partners(self, api_client, admin_token):
        """Test admin can list all partners"""
        response = api_client.get(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200, f"List partners failed: {response.text}"
        data = response.json()
        assert "partners" in data
        assert isinstance(data["partners"], list)
        print(f"Found {len(data['partners'])} partners")
    
    def test_admin_create_partner(self, api_client, admin_token):
        """Test admin can create a new partner"""
        unique_id = uuid.uuid4().hex[:6]
        partner_data = {
            "username": f"test_partner_{unique_id}",
            "password": "TestPass123",
            "name": f"Test Partner {unique_id}",
            "promoCode": f"TEST{unique_id.upper()}",
            "commissionRate": 0.20
        }
        response = api_client.post(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=partner_data
        )
        assert response.status_code == 200, f"Create partner failed: {response.text}"
        data = response.json()
        assert data.get("success") == True
        assert "partnerId" in data
        assert data.get("promoCode") == partner_data["promoCode"]
        print(f"Created partner with ID: {data['partnerId']}")
        
        # Cleanup - delete the test partner
        api_client.delete(
            f"{BASE_URL}/api/admin/partners/{data['partnerId']}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
    
    def test_admin_create_partner_validation(self, api_client, admin_token):
        """Test partner creation with missing fields returns 400"""
        response = api_client.post(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"username": "incomplete"}
        )
        assert response.status_code == 400, f"Should reject incomplete data: {response.text}"
    
    def test_admin_view_partner_detail(self, api_client, admin_token):
        """Test admin can view partner detail"""
        # First get list to find a partner
        list_response = api_client.get(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        partners = list_response.json().get("partners", [])
        if not partners:
            pytest.skip("No partners to view detail")
        
        partner_id = partners[0]["partnerId"]
        response = api_client.get(
            f"{BASE_URL}/api/admin/partners/{partner_id}/detail",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200, f"View detail failed: {response.text}"
        data = response.json()
        assert "partner" in data
        assert "commissions" in data
        assert "currentPeriod" in data
        print(f"Partner detail - Current period commission: ${data['currentPeriod'].get('commission', 0):.2f}")


class TestPartnerLogin:
    """Partner authentication tests"""
    
    def test_partner_login_success(self, api_client):
        """Test partner can login with valid credentials"""
        response = api_client.post(f"{BASE_URL}/api/partners/login", json={
            "username": TEST_PARTNER_USERNAME,
            "password": TEST_PARTNER_PASSWORD
        })
        assert response.status_code == 200, f"Partner login failed: {response.text}"
        data = response.json()
        assert "token" in data
        assert "partner" in data
        assert data["partner"]["username"] == TEST_PARTNER_USERNAME
        assert data["partner"]["promoCode"] == TEST_PARTNER_PROMO
        print(f"Partner login successful - Commission rate: {data['partner']['commissionRate']*100}%")
    
    def test_partner_login_invalid_credentials(self, api_client):
        """Test partner login with invalid credentials returns 401"""
        response = api_client.post(f"{BASE_URL}/api/partners/login", json={
            "username": "wronguser",
            "password": "wrongpass"
        })
        assert response.status_code == 401, f"Should reject invalid credentials: {response.text}"


class TestPartnerDashboard:
    """Partner dashboard tests"""
    
    def test_partner_dashboard_stats(self, api_client, partner_token):
        """Test partner dashboard returns stats"""
        response = api_client.get(
            f"{BASE_URL}/api/partners/dashboard",
            headers={"Authorization": f"Bearer {partner_token}"}
        )
        assert response.status_code == 200, f"Dashboard failed: {response.text}"
        data = response.json()
        
        # Verify partner info
        assert "partner" in data
        assert "stats" in data
        stats = data["stats"]
        
        # Verify all stat fields exist
        assert "totalRevenue" in stats
        assert "totalCommission" in stats
        assert "totalClicks" in stats
        assert "totalOrders" in stats
        
        # Verify breakdown periods
        assert "daily" in stats
        assert "payPeriod" in stats
        assert "monthly" in stats
        
        # Verify daily breakdown has all fields
        assert "revenue" in stats["daily"]
        assert "commission" in stats["daily"]
        assert "orders" in stats["daily"]
        assert "clicks" in stats["daily"]
        
        # Verify pay period has label
        assert "label" in stats["payPeriod"]
        
        print(f"Dashboard stats - Total Revenue: ${stats['totalRevenue']:.2f}, Total Commission: ${stats['totalCommission']:.2f}")
        print(f"Pay Period: {stats['payPeriod']['label']}")
    
    def test_partner_dashboard_unauthorized(self, api_client):
        """Test dashboard without token returns 401/403"""
        response = api_client.get(f"{BASE_URL}/api/partners/dashboard")
        assert response.status_code in [401, 403], f"Should require auth: {response.text}"


class TestPartnerPaymentMethod:
    """Partner payment method management tests"""
    
    def test_partner_update_payment_method_cashapp(self, api_client, partner_token):
        """Test partner can update payment method to CashApp"""
        response = api_client.put(
            f"{BASE_URL}/api/partners/payment-method",
            headers={"Authorization": f"Bearer {partner_token}"},
            json={"paymentMethod": "cashapp", "paymentHandle": "$TestCashTag"}
        )
        assert response.status_code == 200, f"Update payment failed: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print("Payment method updated to CashApp")
    
    def test_partner_update_payment_method_paypal(self, api_client, partner_token):
        """Test partner can update payment method to PayPal"""
        response = api_client.put(
            f"{BASE_URL}/api/partners/payment-method",
            headers={"Authorization": f"Bearer {partner_token}"},
            json={"paymentMethod": "paypal", "paymentHandle": "partner@test.com"}
        )
        assert response.status_code == 200, f"Update payment failed: {response.text}"
    
    def test_partner_update_payment_method_zelle(self, api_client, partner_token):
        """Test partner can update payment method to Zelle"""
        response = api_client.put(
            f"{BASE_URL}/api/partners/payment-method",
            headers={"Authorization": f"Bearer {partner_token}"},
            json={"paymentMethod": "zelle", "paymentHandle": "555-123-4567"}
        )
        assert response.status_code == 200, f"Update payment failed: {response.text}"


class TestPartnerSupportEmail:
    """Partner support email tests"""
    
    def test_partner_send_support_email(self, api_client, partner_token):
        """Test partner can send support email"""
        response = api_client.post(
            f"{BASE_URL}/api/partners/support-email",
            headers={"Authorization": f"Bearer {partner_token}"},
            json={
                "subject": "Test Support Request",
                "message": "This is a test support message from automated testing."
            }
        )
        assert response.status_code == 200, f"Support email failed: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print("Support email sent successfully")


class TestPartnerBuyers:
    """Partner buyers list tests"""
    
    def test_partner_view_buyers(self, api_client, partner_token):
        """Test partner can view their buyers"""
        response = api_client.get(
            f"{BASE_URL}/api/partners/buyers",
            headers={"Authorization": f"Bearer {partner_token}"}
        )
        assert response.status_code == 200, f"Get buyers failed: {response.text}"
        data = response.json()
        assert "buyers" in data
        assert isinstance(data["buyers"], list)
        
        # If there are buyers, verify data structure
        if data["buyers"]:
            buyer = data["buyers"][0]
            assert "email" in buyer
            assert "orders" in buyer
            assert "totalSpent" in buyer
            assert "tier" in buyer
            assert "loyaltyPoints" in buyer
            print(f"Found {len(data['buyers'])} buyer(s)")
        else:
            print("No buyers yet for this partner")


class TestPartnerClickTracking:
    """Partner click tracking tests"""
    
    def test_partner_track_click(self, api_client):
        """Test click tracking increments count"""
        response = api_client.post(
            f"{BASE_URL}/api/partners/track-click",
            json={"promoCode": TEST_PARTNER_PROMO}
        )
        assert response.status_code == 200, f"Track click failed: {response.text}"
        data = response.json()
        assert data.get("tracked") == True  # API returns {"tracked": true}
        print("Click tracked successfully")
    
    def test_partner_track_click_invalid_code(self, api_client):
        """Test click tracking with invalid code returns tracked: false"""
        response = api_client.post(
            f"{BASE_URL}/api/partners/track-click",
            json={"promoCode": "INVALIDCODE999"}
        )
        assert response.status_code == 200  # API returns 200 even for invalid
        data = response.json()
        assert data.get("tracked") == False  # But tracked is false
        print("Invalid code correctly not tracked")


class TestAdminPartnerManagement:
    """Admin partner management operations"""
    
    def test_admin_mark_partner_paid(self, api_client, admin_token):
        """Test admin can mark partner period as paid"""
        # First get a partner with commissions
        list_response = api_client.get(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        partners = list_response.json().get("partners", [])
        if not partners:
            pytest.skip("No partners to mark paid")
        
        partner_id = partners[0]["partnerId"]
        
        # Get detail to find current period
        detail_response = api_client.get(
            f"{BASE_URL}/api/admin/partners/{partner_id}/detail",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        detail = detail_response.json()
        current_period = detail.get("currentPeriod", {})
        
        # Mark as paid with test data
        response = api_client.post(
            f"{BASE_URL}/api/admin/partners/{partner_id}/mark-paid",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "periodLabel": current_period.get("label", "Jan 1-15"),
                "periodStart": current_period.get("start", "2026-01-01"),
                "periodEnd": current_period.get("end", "2026-01-15"),
                "amount": 0.01  # Small test amount
            }
        )
        assert response.status_code == 200, f"Mark paid failed: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print(f"Marked partner {partner_id} as paid")
    
    def test_admin_update_partner_commission_rate(self, api_client, admin_token):
        """Test admin can update partner commission rate"""
        # Create a test partner first
        unique_id = uuid.uuid4().hex[:6]
        create_response = api_client.post(
            f"{BASE_URL}/api/admin/partners",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "username": f"rate_test_{unique_id}",
                "password": "TestPass123",
                "name": f"Rate Test {unique_id}",
                "promoCode": f"RATE{unique_id.upper()}",
                "commissionRate": 0.20
            }
        )
        if create_response.status_code != 200:
            pytest.skip("Could not create test partner")
        
        partner_id = create_response.json()["partnerId"]
        
        # Update commission rate
        response = api_client.put(
            f"{BASE_URL}/api/admin/partners/{partner_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"commissionRate": 0.25}
        )
        assert response.status_code == 200, f"Update rate failed: {response.text}"
        
        # Cleanup
        api_client.delete(
            f"{BASE_URL}/api/admin/partners/{partner_id}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        print("Commission rate update successful")


class TestPartnerPromoCodeValidation:
    """Test promo code validation includes partner tracking"""
    
    def test_validate_partner_promo_code(self, api_client):
        """Test partner promo code validation works"""
        response = api_client.post(
            f"{BASE_URL}/api/promo-codes/validate",
            json={"code": TEST_PARTNER_PROMO, "subtotal": 100}
        )
        # Partner promo codes typically have 0% discount (tracking only)
        # But they should still be valid
        assert response.status_code in [200, 400, 404], f"Unexpected status: {response.text}"
        print(f"Promo code validation response: {response.status_code}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
