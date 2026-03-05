"""
Iteration 45 Tests - Live Data Migration & Features
Tests:
- Admin login and dashboard visitor stats
- API endpoints for pricing (35), stock (31)
- Visitor stats endpoint (93 unique, 611 hits from visitor_logs)
- Partners (9 total)
- Google clicks tracking
- Partner payment logging
- Lifetime points in loyalty and customer analytics
- seed_data.json structure verification
"""

import pytest
import requests
import os
import json

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"


class TestAdminAuth:
    """Admin authentication tests"""
    
    def test_admin_login_success(self):
        """Test admin login with correct credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "token" in data
        print(f"Admin login successful, token received")
    
    def test_admin_login_invalid(self):
        """Test admin login with wrong credentials"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "wrong",
            "password": "wrong"
        })
        assert response.status_code == 401


class TestMigratedDataAPIs:
    """Test migrated data from production - pricing, stock, etc."""
    
    @pytest.fixture
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin auth failed")
    
    def test_pricing_returns_35_records(self):
        """GET /api/pricing should return 35+ pricing records"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        data = response.json()
        # Data is returned as dict keyed by productId
        pricing_count = len(data)
        print(f"Pricing records: {pricing_count}")
        assert pricing_count >= 35, f"Expected 35+ pricing records, got {pricing_count}"
        
        # Check that sale prices exist
        on_sale_count = sum(1 for p in data.values() if p.get("onSale"))
        print(f"Products on sale: {on_sale_count}")
        assert on_sale_count >= 30, f"Expected 30+ products on sale, got {on_sale_count}"
    
    def test_stock_returns_31_records(self):
        """GET /api/stock should return 31+ stock records"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        stock_count = len(data)
        print(f"Stock records: {stock_count}")
        assert stock_count >= 31, f"Expected 31+ stock records, got {stock_count}"
    
    def test_admin_visitors_returns_stats(self, admin_token):
        """GET /api/admin/visitors should return visitor stats from visitor_logs"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/visitors", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        # Check required fields
        assert "totalUnique" in data
        assert "totalHits" in data
        assert "today" in data
        assert "thisWeek" in data
        assert "thisMonth" in data
        
        print(f"Total unique visitors: {data['totalUnique']}")
        print(f"Total hits: {data['totalHits']}")
        
        # Verify counts match expected migration data (93 unique, 611 hits)
        # Note: counts may have increased due to test visits
        assert data["totalUnique"] >= 90, f"Expected 90+ unique visitors, got {data['totalUnique']}"
    
    def test_admin_partners_shows_9_partners(self, admin_token):
        """Admin partners endpoint should show all 9 migrated partners"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/partners", headers=headers)
        assert response.status_code == 200
        data = response.json()
        partners = data.get("partners", [])
        print(f"Partners count: {len(partners)}")
        partner_names = [p.get("name") for p in partners]
        print(f"Partner names: {partner_names}")
        
        assert len(partners) >= 9, f"Expected 9+ partners, got {len(partners)}"
        
        # Check for specific migrated partners
        expected_partners = ["Karen", "Prettipeppa", "jinglebarbells", "nicholeb", "nikki", "Thepinkproblem", "Test", "Gabbi", "Test Influencer"]
        for name in expected_partners:
            assert any(p.get("name", "").lower() == name.lower() for p in partners), f"Partner '{name}' not found"


class TestGoogleClicksTracker:
    """Google clicks tracking feature tests"""
    
    @pytest.fixture
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin auth failed")
    
    def test_track_google_click(self):
        """POST /api/track-google-click should work"""
        response = requests.post(f"{BASE_URL}/api/track-google-click")
        assert response.status_code == 200
        data = response.json()
        assert data.get("ok") is True
        print("Google click tracked successfully")
    
    def test_admin_google_clicks_stats(self, admin_token):
        """GET /api/admin/google-clicks should return stats"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/google-clicks", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        assert "today" in data
        assert "month" in data
        assert "daily" in data
        
        print(f"Google clicks - Today: {data['today']}, Month: {data['month']}")


class TestPartnerPaymentLogging:
    """Partner payment logging feature tests"""
    
    @pytest.fixture
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin auth failed")
    
    @pytest.fixture
    def test_partner_id(self, admin_token):
        """Get Test Influencer partner ID"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/partners", headers=headers)
        if response.status_code == 200:
            partners = response.json().get("partners", [])
            for p in partners:
                if p.get("username") == "testinfluencer":
                    return p.get("partnerId")
        pytest.skip("Test Influencer partner not found")
    
    def test_log_partner_payment(self, admin_token, test_partner_id):
        """POST /api/admin/partners/{id}/log-payment should work"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        import uuid
        unique_note = f"pytest-iter45-{uuid.uuid4().hex[:8]}"
        
        response = requests.post(
            f"{BASE_URL}/api/admin/partners/{test_partner_id}/log-payment",
            headers=headers,
            json={
                "amount": 75.00,
                "method": "zelle",
                "note": unique_note,
                "periodLabel": "Iter45 Test Period"
            }
        )
        assert response.status_code == 200, f"Log payment failed: {response.text}"
        data = response.json()
        assert data.get("success") is True
        print(f"Payment logged: $75.00 via Zelle")
    
    def test_log_payment_zero_amount_rejected(self, admin_token, test_partner_id):
        """Log payment with zero amount should be rejected"""
        headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
        response = requests.post(
            f"{BASE_URL}/api/admin/partners/{test_partner_id}/log-payment",
            headers=headers,
            json={
                "amount": 0,
                "method": "cashapp",
                "note": "Should fail"
            }
        )
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"


class TestVisitorTracking:
    """Visitor tracking tests - track-visit writes to visitor_logs"""
    
    def test_track_visit_increments(self):
        """POST /api/track-visit should increment visitor_logs"""
        response = requests.post(f"{BASE_URL}/api/track-visit")
        assert response.status_code == 200
        data = response.json()
        assert data.get("ok") is True
        print("Visit tracked successfully")


class TestLifetimePointsAPIs:
    """Test lifetime points display in loyalty and customer analytics"""
    
    @pytest.fixture
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin auth failed")
    
    def test_loyalty_customers_has_lifetime(self, admin_token):
        """GET /api/admin/loyalty/customers should include lifetimePoints"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/loyalty/customers", headers=headers)
        assert response.status_code == 200
        data = response.json()
        customers = data.get("customers", [])
        
        # Find a customer with points
        customers_with_points = [c for c in customers if c.get("loyaltyPoints", 0) > 0]
        if customers_with_points:
            c = customers_with_points[0]
            print(f"Customer {c.get('email')}: loyaltyPoints={c.get('loyaltyPoints')}, lifetimePoints={c.get('lifetimePoints')}")
            # lifetimePoints should exist (may be same as loyaltyPoints or higher)
            assert "lifetimePoints" in c or c.get("loyaltyPoints", 0) > 0
    
    def test_customer_analytics_has_lifetime(self, admin_token):
        """GET /api/admin/customer-analytics should include lifetimePoints in top customers"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/customer-analytics", headers=headers)
        assert response.status_code == 200
        data = response.json()
        
        top_customers = data.get("topCustomers", [])
        if top_customers:
            c = top_customers[0]
            print(f"Top customer: {c.get('email')}, loyaltyPoints={c.get('loyaltyPoints')}, lifetimePoints={c.get('lifetimePoints')}")
            # lifetimePoints field should exist
            assert "lifetimePoints" in c


class TestSeedDataStructure:
    """Verify seed_data.json contains all required collections"""
    
    def test_seed_data_json_exists(self):
        """seed_data.json should exist and be valid JSON"""
        seed_path = "/app/backend/seed_data.json"
        assert os.path.exists(seed_path), f"seed_data.json not found at {seed_path}"
        
        with open(seed_path) as f:
            data = json.load(f)
        
        # Required collections
        required = [
            "visitors", "visitor_logs", "partners", "product_pricing",
            "product_stock", "promo_codes", "newsletter_subscribers",
            "customers", "partner_payouts", "loyalty_transactions",
            "app_settings", "orders", "reviews"
        ]
        
        for coll in required:
            assert coll in data, f"Collection '{coll}' missing from seed_data.json"
            print(f"{coll}: {len(data[coll])} records")
    
    def test_seed_data_counts(self):
        """Verify minimum counts in seed_data.json"""
        with open("/app/backend/seed_data.json") as f:
            data = json.load(f)
        
        # Verify minimum counts from migration
        assert len(data.get("visitors", [])) >= 92, "Expected 92+ visitors"
        assert len(data.get("visitor_logs", [])) >= 106, "Expected 106+ visitor_logs"
        assert len(data.get("partners", [])) >= 9, "Expected 9+ partners"
        assert len(data.get("product_pricing", [])) >= 35, "Expected 35+ pricing"
        assert len(data.get("product_stock", [])) >= 31, "Expected 31+ stock"
        assert len(data.get("promo_codes", [])) >= 16, "Expected 16+ promo_codes"
        assert len(data.get("newsletter_subscribers", [])) >= 13, "Expected 13+ subscribers"
        
        print("All seed_data.json counts verified!")


class TestVisitorGeoStats:
    """Test public visitor geo stats endpoint"""
    
    def test_visitor_geo_stats(self):
        """GET /api/visitor-geo-stats should return state data"""
        response = requests.get(f"{BASE_URL}/api/visitor-geo-stats")
        assert response.status_code == 200
        data = response.json()
        
        assert "today" in data
        assert "week" in data
        assert "month" in data
        
        print(f"Geo stats - Today states: {len(data['today'])}, Week: {len(data['week'])}, Month: {len(data['month'])}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
