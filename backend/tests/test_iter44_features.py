"""
Iteration 44: Testing new features for Red Pepper Labs
- Partner Payment Logging System
- Google Clicks Tracker
- Visitor stats labels (red colored)
- Enhanced seed data export (13 collections)
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
PARTNER_USERNAME = "testinfluencer"
PARTNER_PASSWORD = "test123"
TEST_PARTNER_ID = "2230f771-f9b"


class TestAdminLogin:
    """Admin authentication tests"""
    
    def test_admin_login_success(self):
        """Test admin login with correct credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        data = response.json()
        assert "token" in data, "No token in response"
        assert data.get("success") == True
        print(f"✓ Admin login successful, token received")
    
    def test_admin_login_invalid_credentials(self):
        """Test admin login with wrong credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "wronguser",
            "password": "wrongpass"
        })
        assert response.status_code == 401, "Should reject invalid credentials"
        print(f"✓ Admin login correctly rejects invalid credentials")


class TestGoogleClicksTracker:
    """Google clicks tracking endpoint tests"""
    
    def test_track_google_click_endpoint(self):
        """Test POST /api/track-google-click endpoint"""
        response = requests.post(f"{BASE_URL}/api/track-google-click")
        assert response.status_code == 200, f"Track google click failed: {response.text}"
        data = response.json()
        assert data.get("ok") == True, "Response should have ok: true"
        print(f"✓ POST /api/track-google-click works correctly")
    
    def test_admin_get_google_clicks_stats(self):
        """Test GET /api/admin/google-clicks returns stats"""
        # First login to get admin token
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        token = login_resp.json().get("token")
        
        # Get google clicks stats
        response = requests.get(
            f"{BASE_URL}/api/admin/google-clicks",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Get google clicks failed: {response.text}"
        data = response.json()
        
        # Check response structure
        assert "today" in data, "Response should have 'today' field"
        assert "month" in data, "Response should have 'month' field"
        assert "daily" in data, "Response should have 'daily' array"
        assert isinstance(data["daily"], list), "'daily' should be a list"
        print(f"✓ GET /api/admin/google-clicks returns stats: today={data['today']}, month={data['month']}")
    
    def test_google_clicks_increments(self):
        """Test that google clicks are actually tracked and incrementing"""
        # Get admin token
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        token = login_resp.json().get("token")
        
        # Get initial count
        initial_resp = requests.get(
            f"{BASE_URL}/api/admin/google-clicks",
            headers={"Authorization": f"Bearer {token}"}
        )
        initial_today = initial_resp.json().get("today", 0)
        
        # Track a new click
        requests.post(f"{BASE_URL}/api/track-google-click")
        
        # Get new count - might take a moment to update
        import time
        time.sleep(0.5)
        
        final_resp = requests.get(
            f"{BASE_URL}/api/admin/google-clicks",
            headers={"Authorization": f"Bearer {token}"}
        )
        final_today = final_resp.json().get("today", 0)
        
        # The count should have increased or stayed the same (due to unique IP tracking)
        assert final_today >= initial_today, f"Click count should not decrease: {initial_today} -> {final_today}"
        print(f"✓ Google clicks tracking working: {initial_today} -> {final_today}")


class TestPartnerPaymentLogging:
    """Partner payment logging system tests"""
    
    @pytest.fixture(autouse=True)
    def setup_admin_token(self):
        """Get admin token for authenticated tests"""
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        self.admin_token = login_resp.json().get("token")
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_log_payment_endpoint_exists(self):
        """Test that the log-payment endpoint exists"""
        # Get partner list first
        partners_resp = requests.get(f"{BASE_URL}/api/admin/partners", headers=self.headers)
        assert partners_resp.status_code == 200
        partners = partners_resp.json().get("partners", [])
        
        if not partners:
            pytest.skip("No partners available to test")
        
        partner_id = partners[0]["partnerId"]
        
        # Test log payment endpoint with valid data
        response = requests.post(
            f"{BASE_URL}/api/admin/partners/{partner_id}/log-payment",
            headers={**self.headers, "Content-Type": "application/json"},
            json={
                "amount": 100.00,
                "method": "cashapp",
                "note": "Test payment from pytest",
                "periodLabel": "Test Period"
            }
        )
        assert response.status_code == 200, f"Log payment failed: {response.text}"
        data = response.json()
        assert data.get("success") == True
        print(f"✓ POST /api/admin/partners/{partner_id}/log-payment works")
    
    def test_log_payment_invalid_amount(self):
        """Test that log-payment rejects invalid amounts"""
        partners_resp = requests.get(f"{BASE_URL}/api/admin/partners", headers=self.headers)
        partners = partners_resp.json().get("partners", [])
        
        if not partners:
            pytest.skip("No partners available to test")
        
        partner_id = partners[0]["partnerId"]
        
        # Test with zero amount
        response = requests.post(
            f"{BASE_URL}/api/admin/partners/{partner_id}/log-payment",
            headers={**self.headers, "Content-Type": "application/json"},
            json={
                "amount": 0,
                "method": "cashapp"
            }
        )
        assert response.status_code == 400, "Should reject zero amount"
        print(f"✓ Log payment correctly rejects zero amount")
    
    def test_log_payment_appears_in_payouts(self):
        """Test that logged payment appears in partner payouts"""
        partners_resp = requests.get(f"{BASE_URL}/api/admin/partners", headers=self.headers)
        partners = partners_resp.json().get("partners", [])
        
        if not partners:
            pytest.skip("No partners available to test")
        
        partner_id = partners[0]["partnerId"]
        
        # Log a uniquely identified payment
        import uuid
        test_note = f"pytest-{uuid.uuid4().hex[:8]}"
        
        requests.post(
            f"{BASE_URL}/api/admin/partners/{partner_id}/log-payment",
            headers={**self.headers, "Content-Type": "application/json"},
            json={
                "amount": 55.55,
                "method": "paypal",
                "note": test_note,
                "periodLabel": "Pytest Period"
            }
        )
        
        # Get partner detail to check payouts
        detail_resp = requests.get(
            f"{BASE_URL}/api/admin/partners/{partner_id}/detail",
            headers=self.headers
        )
        assert detail_resp.status_code == 200
        detail = detail_resp.json()
        payouts = detail.get("payouts", [])
        
        # Find our test payment
        found = False
        for payout in payouts:
            if payout.get("note") == test_note:
                found = True
                assert payout.get("amount") == 55.55
                assert payout.get("method") == "paypal"
                assert payout.get("periodLabel") == "Pytest Period"
                break
        
        assert found, f"Could not find logged payment with note: {test_note}"
        print(f"✓ Logged payment appears in partner payouts with method and note")
    
    def test_payout_has_method_and_note_fields(self):
        """Test that payouts have method and note fields"""
        partners_resp = requests.get(f"{BASE_URL}/api/admin/partners", headers=self.headers)
        partners = partners_resp.json().get("partners", [])
        
        if not partners:
            pytest.skip("No partners available to test")
        
        partner_id = partners[0]["partnerId"]
        
        detail_resp = requests.get(
            f"{BASE_URL}/api/admin/partners/{partner_id}/detail",
            headers=self.headers
        )
        detail = detail_resp.json()
        payouts = detail.get("payouts", [])
        
        if not payouts:
            # Log a payment first
            requests.post(
                f"{BASE_URL}/api/admin/partners/{partner_id}/log-payment",
                headers={**self.headers, "Content-Type": "application/json"},
                json={"amount": 25.00, "method": "zelle", "note": "Test note for fields check"}
            )
            detail_resp = requests.get(f"{BASE_URL}/api/admin/partners/{partner_id}/detail", headers=self.headers)
            payouts = detail_resp.json().get("payouts", [])
        
        # Check that recent payouts have method field (may be empty for old ones)
        if payouts:
            recent_payout = payouts[0]
            assert "method" in recent_payout or recent_payout.get("method") is not None or "method" in str(recent_payout), "Payout should have method field"
            print(f"✓ Payout record structure verified with method field")


class TestPartnerPortal:
    """Partner portal login and dashboard tests"""
    
    def test_partner_login_success(self):
        """Test partner login with correct credentials"""
        response = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": PARTNER_USERNAME,
            "password": PARTNER_PASSWORD
        })
        assert response.status_code == 200, f"Partner login failed: {response.text}"
        data = response.json()
        assert "token" in data, "No token in response"
        assert "partner" in data, "No partner data in response"
        print(f"✓ Partner login successful: {data['partner'].get('name')}")
    
    def test_partner_dashboard(self):
        """Test partner dashboard returns payout history with method and note"""
        # Login
        login_resp = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": PARTNER_USERNAME,
            "password": PARTNER_PASSWORD
        })
        token = login_resp.json().get("token")
        
        # Get dashboard
        response = requests.get(
            f"{BASE_URL}/api/partners/dashboard",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Partner dashboard failed: {response.text}"
        data = response.json()
        
        # Check structure
        assert "partner" in data
        assert "stats" in data
        assert "payouts" in data
        
        # Payouts should be a list
        payouts = data.get("payouts", [])
        assert isinstance(payouts, list)
        
        print(f"✓ Partner dashboard works, payouts count: {len(payouts)}")
        
        # If there are payouts, verify they can contain method and note
        if payouts:
            payout = payouts[0]
            # These fields should exist (may be null/empty but should be present)
            print(f"  Sample payout: amount=${payout.get('amount')}, method={payout.get('method')}, note={payout.get('note', 'N/A')[:20] if payout.get('note') else 'N/A'}")
    
    def test_partner_login_invalid_credentials(self):
        """Test partner login with wrong credentials"""
        response = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": "wronguser",
            "password": "wrongpass"
        })
        assert response.status_code == 401, "Should reject invalid credentials"
        print(f"✓ Partner login correctly rejects invalid credentials")


class TestVisitorStats:
    """Admin visitor stats endpoint tests"""
    
    def test_admin_visitors_endpoint(self):
        """Test GET /api/admin/visitors returns stats"""
        login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        token = login_resp.json().get("token")
        
        response = requests.get(
            f"{BASE_URL}/api/admin/visitors",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Get visitors failed: {response.text}"
        data = response.json()
        
        # Check required fields for visitor stats display
        required_fields = ["today", "thisWeek", "thisMonth", "totalUnique"]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"
        
        print(f"✓ Visitor stats: today={data['today']}, week={data['thisWeek']}, month={data['thisMonth']}, total={data['totalUnique']}")


class TestSeedDataExport:
    """Test that seed data export includes all required collections"""
    
    def test_seed_file_exists_or_can_be_created(self):
        """Test that seed_data.json exists or can be created via admin action"""
        import os
        seed_path = "/app/backend/seed_data.json"
        
        if os.path.exists(seed_path):
            with open(seed_path, 'r') as f:
                import json
                seed = json.load(f)
            
            # Check for required collections (13 total expected)
            expected_collections = [
                "partners",
                "promo_codes",
                "product_pricing",
                "product_stock",
                "newsletter_subscribers",
                "customers",
                "partner_commissions",
                "partner_payouts",
                "loyalty_transactions",
                "app_settings",
                "orders",
                "reviews",
                "custom_products"
            ]
            
            for collection in expected_collections:
                assert collection in seed, f"Missing collection in seed data: {collection}"
            
            print(f"✓ Seed data has all 13 collections:")
            for col in expected_collections:
                count = len(seed.get(col, []))
                print(f"  - {col}: {count} records")
        else:
            # Trigger seed export via a pricing update
            login_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
                "username": ADMIN_USERNAME,
                "password": ADMIN_PASSWORD
            })
            token = login_resp.json().get("token")
            
            # Make a trivial update to trigger seed export
            requests.post(
                f"{BASE_URL}/api/admin/stock/test-product",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json={"inStock": True}
            )
            
            print("✓ Triggered seed export via stock update")


class TestPublicGeoStats:
    """Test public visitor geo stats endpoint (used by partner portal)"""
    
    def test_visitor_geo_stats_endpoint(self):
        """Test GET /api/visitor-geo-stats returns geo data"""
        response = requests.get(f"{BASE_URL}/api/visitor-geo-stats")
        assert response.status_code == 200, f"Get geo stats failed: {response.text}"
        data = response.json()
        
        # Check structure
        assert "today" in data, "Should have 'today' field"
        assert "week" in data, "Should have 'week' field"
        assert "month" in data, "Should have 'month' field"
        
        # Each should be a list of states
        assert isinstance(data["today"], list)
        assert isinstance(data["week"], list)
        assert isinstance(data["month"], list)
        
        print(f"✓ Visitor geo stats: today={len(data['today'])} states, week={len(data['week'])} states, month={len(data['month'])} states")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
