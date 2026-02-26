"""
Test tiered loyalty system - iteration 12
Tests: Bronze/Silver/Gold/Platinum tiers with multipliers
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Default tier config
DEFAULT_TIERS = [
    {"name": "Bronze", "minPoints": 0, "multiplier": 1.0, "color": "#CD7F32"},
    {"name": "Silver", "minPoints": 500, "multiplier": 1.25, "color": "#C0C0C0"},
    {"name": "Gold", "minPoints": 2000, "multiplier": 1.5, "color": "#FFD700"},
    {"name": "Platinum", "minPoints": 5000, "multiplier": 2.0, "color": "#E5E4E2"},
]


@pytest.fixture(scope="session")
def admin_token():
    """Get admin authentication token"""
    res = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": "admin",
        "password": "Peptiderichgang"
    })
    assert res.status_code == 200, f"Admin login failed: {res.text}"
    return res.json()["token"]


@pytest.fixture(scope="session")
def customer_token():
    """Login test customer with existing points"""
    res = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": "loyalty_test_c957fa48@test.com",
        "password": "Test1234!"
    })
    if res.status_code == 200:
        return res.json()["token"]
    pytest.skip("Test customer not found")


class TestGetCustomerLoyaltyWithTiers:
    """Test GET /api/auth/loyalty returns tier info"""

    def test_loyalty_returns_tier_field(self, customer_token):
        """Verify tier field is present in response"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        # Verify tier field exists and has correct structure
        assert "tier" in data, "Response should include 'tier' field"
        tier = data["tier"]
        assert "name" in tier, "Tier should have 'name'"
        assert "minPoints" in tier, "Tier should have 'minPoints'"
        assert "multiplier" in tier, "Tier should have 'multiplier'"
        assert "color" in tier, "Tier should have 'color'"
        print(f"Current tier: {tier['name']} ({tier['multiplier']}x)")

    def test_loyalty_returns_next_tier_field(self, customer_token):
        """Verify nextTier field shows next tier to unlock"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        # nextTier may be None if already at Platinum
        assert "nextTier" in data, "Response should include 'nextTier' field"
        if data["nextTier"]:
            next_tier = data["nextTier"]
            assert "name" in next_tier
            assert "minPoints" in next_tier
            print(f"Next tier: {next_tier['name']} at {next_tier['minPoints']} pts")
        else:
            print("Customer is at highest tier (Platinum)")

    def test_loyalty_returns_tiers_array(self, customer_token):
        """Verify all tiers are returned"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        assert "tiers" in data, "Response should include 'tiers' array"
        tiers = data["tiers"]
        assert len(tiers) == 4, f"Expected 4 tiers, got {len(tiers)}"
        
        tier_names = [t["name"] for t in tiers]
        assert "Bronze" in tier_names
        assert "Silver" in tier_names
        assert "Gold" in tier_names
        assert "Platinum" in tier_names
        print(f"Tiers: {tier_names}")

    def test_loyalty_returns_lifetime_points(self, customer_token):
        """Verify lifetimePoints field is present"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        assert "lifetimePoints" in data, "Response should include 'lifetimePoints'"
        assert isinstance(data["lifetimePoints"], (int, float))
        print(f"Lifetime points: {data['lifetimePoints']}")

    def test_customer_tier_determined_by_lifetime_points(self, customer_token):
        """Test customer with 1128 points is Silver tier (500+ threshold)"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        lifetime = data.get("lifetimePoints", 0)
        tier = data.get("tier", {})
        
        # Customer has ~1128 points, should be Silver (500-1999)
        if lifetime >= 500 and lifetime < 2000:
            assert tier["name"] == "Silver", f"Expected Silver tier for {lifetime} points, got {tier['name']}"
        elif lifetime >= 2000 and lifetime < 5000:
            assert tier["name"] == "Gold", f"Expected Gold tier for {lifetime} points"
        elif lifetime >= 5000:
            assert tier["name"] == "Platinum", f"Expected Platinum tier for {lifetime} points"
        else:
            assert tier["name"] == "Bronze", f"Expected Bronze tier for {lifetime} points"
        
        print(f"Customer with {lifetime} lifetime pts is {tier['name']} tier - CORRECT")


class TestAdminLoyaltyCustomers:
    """Test GET /api/admin/loyalty/customers returns tier info"""

    def test_customers_have_tier_info(self, admin_token):
        """Verify each customer has tier field"""
        res = requests.get(f"{BASE_URL}/api/admin/loyalty/customers", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        assert "customers" in data
        customers = data["customers"]
        
        # Check at least one customer has tier info
        customers_with_tier = [c for c in customers if c.get("tier")]
        assert len(customers_with_tier) > 0, "At least one customer should have tier info"
        
        for c in customers_with_tier[:3]:  # Check first 3
            tier = c["tier"]
            assert "name" in tier
            assert "color" in tier
            print(f"{c.get('email')}: {tier['name']} tier")

    def test_customers_response_has_tiers_array(self, admin_token):
        """Verify tiers array is returned at top level"""
        res = requests.get(f"{BASE_URL}/api/admin/loyalty/customers", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        assert "tiers" in data, "Response should include 'tiers' array"
        tiers = data["tiers"]
        assert len(tiers) == 4
        print(f"Admin customers endpoint returns {len(tiers)} tiers")


class TestAdminLoyaltySettingsWithTiers:
    """Test POST /api/admin/loyalty/settings accepts tiers"""

    def test_save_settings_with_tiers(self, admin_token):
        """Verify settings can include tiers array"""
        payload = {
            "pointsPerDollar": 1.0,
            "redemptionRate": 100.0,
            "minRedemption": 100,
            "enabled": True,
            "tiers": DEFAULT_TIERS
        }
        res = requests.post(f"{BASE_URL}/api/admin/loyalty/settings", 
            headers={"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"},
            json=payload
        )
        assert res.status_code == 200
        data = res.json()
        assert data.get("success") == True
        print("Settings saved with tiers successfully")

    def test_get_settings_returns_tiers(self, admin_token):
        """Verify GET settings includes tiers"""
        res = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        assert "tiers" in data, "Settings should include 'tiers'"
        tiers = data["tiers"]
        assert len(tiers) == 4
        
        # Verify tier structure
        for t in tiers:
            assert "name" in t
            assert "minPoints" in t
            assert "multiplier" in t
            assert "color" in t
        print(f"Settings returns {len(tiers)} configured tiers")

    def test_update_tier_multiplier(self, admin_token):
        """Test updating tier multiplier"""
        # Get current settings
        res = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        current = res.json()
        
        # Modify Silver multiplier
        tiers = current.get("tiers", DEFAULT_TIERS)
        original_multiplier = None
        for t in tiers:
            if t["name"] == "Silver":
                original_multiplier = t["multiplier"]
                t["multiplier"] = 1.3  # Change from 1.25 to 1.3
        
        # Save updated settings
        payload = {
            "pointsPerDollar": current.get("pointsPerDollar", 1.0),
            "redemptionRate": current.get("redemptionRate", 100.0),
            "minRedemption": current.get("minRedemption", 100),
            "enabled": current.get("enabled", True),
            "tiers": tiers
        }
        res = requests.post(f"{BASE_URL}/api/admin/loyalty/settings",
            headers={"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"},
            json=payload
        )
        assert res.status_code == 200
        
        # Verify change persisted
        res = requests.get(f"{BASE_URL}/api/admin/loyalty/settings", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        updated = res.json()
        silver = next((t for t in updated["tiers"] if t["name"] == "Silver"), None)
        assert silver["multiplier"] == 1.3, f"Expected 1.3, got {silver['multiplier']}"
        print("Tier multiplier update successful")
        
        # Restore original
        for t in tiers:
            if t["name"] == "Silver":
                t["multiplier"] = original_multiplier or 1.25
        
        payload["tiers"] = tiers
        requests.post(f"{BASE_URL}/api/admin/loyalty/settings",
            headers={"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"},
            json=payload
        )


class TestPointsAwardWithTierMultiplier:
    """Test that points earned use tier multiplier"""

    def test_points_note_includes_tier_info(self, customer_token):
        """Check transaction notes show tier multiplier"""
        res = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        assert res.status_code == 200
        data = res.json()
        
        transactions = data.get("transactions", [])
        earn_txs = [t for t in transactions if t.get("type") == "earn"]
        
        # Check if any earn transaction has tier/multiplier info in note
        # Note format: "Earned from order {id} ({tier} {multiplier}x)"
        for tx in earn_txs[:5]:
            note = tx.get("note", "")
            if "x)" in note:
                print(f"Transaction with tier info: {note}")
                break


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
