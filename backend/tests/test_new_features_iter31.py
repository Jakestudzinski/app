"""
Iteration 31 - Testing New Features:
1. GET /api/admin/customer-analytics - New customer analytics dashboard
2. GET /api/admin/partners - Updated with pay period, clicks, conversion data
3. GET /api/loyalty/tiers - Tiers with multipliers for Rewards page
4. Partner dashboard - Copy promo code button, pay period dates, deposit history
5. Admin partners page - Pay period banner, clicks/conversion per partner
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestNewAdminFeatures:
    """Test new admin customer analytics and partner features"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        self.admin_token = None
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        if response.status_code == 200:
            self.admin_token = response.json().get("token")
        yield

    def test_admin_login(self):
        """Verify admin login works"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data.get("success") == True
        print(f"PASS: Admin login successful, token received")

    def test_customer_analytics_endpoint(self):
        """Test new customer analytics dashboard API"""
        if not self.admin_token:
            pytest.skip("Admin token not available")
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/customer-analytics", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Verify required fields exist
        assert "totalCustomers" in data, "Missing totalCustomers"
        assert "tierDistribution" in data, "Missing tierDistribution"
        assert "topCustomers" in data, "Missing topCustomers"
        assert "avgCLV" in data, "Missing avgCLV"
        assert "avgAOV" in data, "Missing avgAOV"
        assert "repeatRate" in data, "Missing repeatRate"
        
        # Verify tier distribution structure
        tier_dist = data.get("tierDistribution", {})
        for tier_name, tier_info in tier_dist.items():
            assert "count" in tier_info, f"Missing count for tier {tier_name}"
            assert "color" in tier_info, f"Missing color for tier {tier_name}"
        
        print(f"PASS: Customer analytics - Total: {data['totalCustomers']}, Top customers: {len(data['topCustomers'])}")

    def test_admin_partners_with_pay_period(self):
        """Test admin partners endpoint includes pay period and clicks/conversion data"""
        if not self.admin_token:
            pytest.skip("Admin token not available")
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/partners", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify currentPayPeriod exists
        assert "currentPayPeriod" in data, "Missing currentPayPeriod in admin partners response"
        pay_period = data.get("currentPayPeriod", {})
        assert "label" in pay_period, "Missing pay period label"
        assert "start" in pay_period, "Missing pay period start"
        assert "end" in pay_period, "Missing pay period end"
        
        # Verify partners have clicks and conversion data
        partners = data.get("partners", [])
        if partners:
            partner = partners[0]
            assert "periodClicks" in partner, "Missing periodClicks in partner data"
            assert "periodConversion" in partner, "Missing periodConversion in partner data"
            print(f"PASS: Admin partners - Pay Period: {pay_period.get('label')}, Partners: {len(partners)}, First partner clicks: {partner.get('periodClicks')}")
        else:
            print("PASS: Admin partners endpoint works but no partners exist")


class TestPartnerFeatures:
    """Test partner login and dashboard features"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Get partner token for authenticated requests"""
        self.partner_token = None
        response = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": "testinfluencer",
            "password": "Partner123"
        })
        if response.status_code == 200:
            self.partner_token = response.json().get("token")
        yield

    def test_partner_login(self):
        """Verify partner login works with correct credentials"""
        response = requests.post(f"{BASE_URL}/api/partners/login", json={
            "username": "testinfluencer",
            "password": "Partner123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        partner = data.get("partner", {})
        assert partner.get("promoCode") == "TESTFLU"
        print(f"PASS: Partner login - Username: {partner.get('username')}, Promo: {partner.get('promoCode')}")

    def test_partner_dashboard_includes_pay_period(self):
        """Test partner dashboard includes pay period label for the UI"""
        if not self.partner_token:
            pytest.skip("Partner token not available")
        
        headers = {"Authorization": f"Bearer {self.partner_token}"}
        response = requests.get(f"{BASE_URL}/api/partners/dashboard", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify stats include pay period info
        stats = data.get("stats", {})
        pay_period = stats.get("payPeriod", {})
        assert "label" in pay_period, "Missing pay period label"
        assert "revenue" in pay_period, "Missing pay period revenue"
        assert "commission" in pay_period, "Missing pay period commission"
        
        # Verify partner promo code for copy button
        partner = data.get("partner", {})
        assert "promoCode" in partner, "Missing promoCode"
        assert partner["promoCode"] == "TESTFLU"
        
        # Verify payouts exist for deposit history
        payouts = data.get("payouts", [])
        
        print(f"PASS: Partner dashboard - Pay Period: {pay_period.get('label')}, Promo: {partner.get('promoCode')}, Payouts: {len(payouts)}")


class TestLoyaltyTiers:
    """Test loyalty tiers endpoint for Rewards page"""

    def test_loyalty_tiers_endpoint(self):
        """Test GET /api/loyalty/tiers returns tiers with multipliers"""
        response = requests.get(f"{BASE_URL}/api/loyalty/tiers")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify tiers exist
        assert "tiers" in data, "Missing tiers in response"
        tiers = data.get("tiers", [])
        assert len(tiers) >= 4, f"Expected at least 4 tiers, got {len(tiers)}"
        
        # Verify tier structure for Rewards page
        expected_tiers = ["Bronze", "Silver", "Gold", "Platinum"]
        tier_names = [t.get("name") for t in tiers]
        for expected in expected_tiers:
            assert expected in tier_names, f"Missing tier: {expected}"
        
        # Verify each tier has multiplier
        for tier in tiers:
            assert "name" in tier
            assert "multiplier" in tier
            assert "color" in tier
            assert "minPoints" in tier
        
        # Verify multipliers are correct
        multipliers = {t["name"]: t["multiplier"] for t in tiers}
        assert multipliers.get("Bronze") == 1.0, f"Bronze multiplier should be 1.0, got {multipliers.get('Bronze')}"
        assert multipliers.get("Silver") == 1.25, f"Silver multiplier should be 1.25, got {multipliers.get('Silver')}"
        assert multipliers.get("Gold") == 1.5, f"Gold multiplier should be 1.5, got {multipliers.get('Gold')}"
        assert multipliers.get("Platinum") == 2.0, f"Platinum multiplier should be 2.0, got {multipliers.get('Platinum')}"
        
        print(f"PASS: Loyalty tiers - {len(tiers)} tiers with correct multipliers: {multipliers}")


class TestRegressionBasics:
    """Quick regression tests for core functionality"""

    def test_homepage_api(self):
        """Test root API endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        print("PASS: Homepage API accessible")

    def test_shop_products(self):
        """Test products are available"""
        response = requests.get(f"{BASE_URL}/api/products/custom")
        assert response.status_code == 200
        print("PASS: Shop products accessible")

    def test_pricing_api(self):
        """Test pricing endpoint"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        print("PASS: Pricing API accessible")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
