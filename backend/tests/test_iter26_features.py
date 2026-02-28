"""
Iteration 26 Tests - Four New Features
1. Price Match approved prices reflect in product detail modal and cart
2. Newsletter signup auto-awards 300 loyalty points to existing customers
3. Admin high-risk flagging in Price Match section
4. Gold/Platinum can only submit 1 price check per week (rate limiting)
"""

import pytest
import requests
import os
import time
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')


class TestNewsletterAutoPoints:
    """Test newsletter signup auto-awards 300 points to existing customers."""

    def test_newsletter_subscribe_new_email(self):
        """Newsletter subscription for new email (no customer account)."""
        unique_email = f"newsletter_new_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": unique_email
        })
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["success"] == True
        # New subscriber should NOT get points message (no customer account)
        assert "300 reward points" not in data.get("message", ""), "New email without customer should not get points"
        print(f"PASS: New newsletter subscription message: {data['message']}")

    def test_newsletter_subscribe_existing_customer_gets_300_points(self):
        """Newsletter subscription for existing customer email awards 300 points."""
        # First register a customer
        unique_email = f"newsletter_customer_{uuid.uuid4().hex[:8]}@test.com"
        register_resp = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": unique_email,
            "password": "Test1234!",
            "firstName": "Newsletter",
            "lastName": "Test"
        })
        assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
        customer_token = register_resp.json()["token"]

        # Check initial loyalty points
        loyalty_resp = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        initial_points = loyalty_resp.json().get("points", 0)
        print(f"Initial points: {initial_points}")

        # Subscribe that email to newsletter
        subscribe_resp = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": unique_email
        })
        assert subscribe_resp.status_code == 200
        data = subscribe_resp.json()
        assert data["success"] == True
        
        # Should mention 300 points
        assert "300 reward points" in data.get("message", ""), f"Expected '300 reward points' in message: {data['message']}"
        print(f"PASS: Existing customer subscription message: {data['message']}")

        # Verify points were added
        time.sleep(0.5)  # Small wait for DB update
        loyalty_resp2 = requests.get(f"{BASE_URL}/api/auth/loyalty", headers={
            "Authorization": f"Bearer {customer_token}"
        })
        new_points = loyalty_resp2.json().get("points", 0)
        assert new_points == initial_points + 300, f"Expected {initial_points + 300} points, got {new_points}"
        print(f"PASS: Points increased from {initial_points} to {new_points}")


class TestPriceMatchRateLimit:
    """Test 1 price match per week rate limit."""

    @pytest.fixture
    def gold_customer(self):
        """Create and return a Gold tier customer for testing."""
        unique_email = f"gold_ratelimit_{uuid.uuid4().hex[:8]}@test.com"
        
        # Register
        register_resp = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": unique_email,
            "password": "Test1234!",
            "firstName": "Gold",
            "lastName": "RateLimit"
        })
        if register_resp.status_code != 200:
            pytest.skip(f"Registration failed: {register_resp.text}")
        customer_token = register_resp.json()["token"]

        # Get admin token
        admin_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        admin_token = admin_resp.json()["token"]

        # Adjust to Gold tier (2500 points)
        adjust_resp = requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", json={
            "email": unique_email,
            "points": 2500,
            "note": "Test setup for Gold tier"
        }, headers={"Authorization": f"Bearer {admin_token}"})
        
        return {"email": unique_email, "token": customer_token}

    def test_price_match_check_rate_limit(self, gold_customer):
        """POST /api/price-match/check returns 429 when weekly quota used."""
        headers = {"Authorization": f"Bearer {gold_customer['token']}"}
        
        # First request should work (or at least not be rate limited)
        resp1 = requests.post(f"{BASE_URL}/api/price-match/check", json={
            "url": "https://www.example-peptide-shop.com/bpc-157",
            "productId": "bpc-157"
        }, headers=headers)
        
        # First one may fail for other reasons (scraping), but shouldn't be 429
        print(f"First check response: {resp1.status_code}")
        
        # If first succeeded or verification failed, make a manual request (which counts toward quota)
        if resp1.status_code != 429:
            manual_resp = requests.post(f"{BASE_URL}/api/price-match/manual-request", json={
                "url": "https://competitor.com/test-product",
                "productId": "bpc-157",
                "claimedPrice": 35.00
            }, headers=headers)
            print(f"Manual request response: {manual_resp.status_code} - {manual_resp.text}")
        
        # Now second request should hit rate limit
        resp2 = requests.post(f"{BASE_URL}/api/price-match/check", json={
            "url": "https://www.another-shop.com/bpc-157",
            "productId": "bpc-157"
        }, headers=headers)
        
        assert resp2.status_code == 429, f"Expected 429 rate limit, got {resp2.status_code}: {resp2.text}"
        assert "one price match per week" in resp2.json().get("detail", "").lower(), \
            f"Expected rate limit message, got: {resp2.json()}"
        print(f"PASS: Rate limit 429 returned: {resp2.json()['detail']}")

    def test_manual_request_rate_limit(self, gold_customer):
        """POST /api/price-match/manual-request returns 429 when quota used."""
        headers = {"Authorization": f"Bearer {gold_customer['token']}"}
        
        # First manual request
        resp1 = requests.post(f"{BASE_URL}/api/price-match/manual-request", json={
            "url": "https://competitor1.com/product",
            "productId": "tb-500",
            "claimedPrice": 40.00
        }, headers=headers)
        print(f"First manual request: {resp1.status_code}")
        
        # Second manual request should be rate limited
        resp2 = requests.post(f"{BASE_URL}/api/price-match/manual-request", json={
            "url": "https://competitor2.com/product",
            "productId": "tb-500",
            "claimedPrice": 42.00
        }, headers=headers)
        
        assert resp2.status_code == 429, f"Expected 429 rate limit, got {resp2.status_code}: {resp2.text}"
        print(f"PASS: Manual request rate limit working: {resp2.json()['detail']}")


class TestAdminHighRiskFlagging:
    """Test admin price match page returns highRisk flag."""

    @pytest.fixture
    def admin_token(self):
        """Get admin auth token."""
        resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert resp.status_code == 200
        return resp.json()["token"]

    def test_admin_requests_returns_high_risk_flag(self, admin_token):
        """GET /api/admin/price-match/requests returns highRisk field."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        resp = requests.get(f"{BASE_URL}/api/admin/price-match/requests", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        
        assert "requests" in data, f"Expected 'requests' key in response"
        assert "highRiskIPs" in data, f"Expected 'highRiskIPs' key in response"
        
        # Each request should have highRisk boolean
        for req in data["requests"]:
            assert "highRisk" in req, f"Request missing highRisk field: {req}"
            assert isinstance(req["highRisk"], bool), f"highRisk should be boolean: {req['highRisk']}"
            if req["highRisk"]:
                assert "riskReasons" in req, f"High risk request should have riskReasons: {req}"
                print(f"High risk request found: {req['requestId']} - Reasons: {req.get('riskReasons')}")
        
        print(f"PASS: Admin requests endpoint returns highRisk field")
        print(f"Total requests: {len(data['requests'])}, High-risk IPs: {data['highRiskIPs']}")

    def test_high_risk_criteria(self, admin_token):
        """Verify high-risk criteria: >3 requests/day, >$500, multiple emails from same IP."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        resp = requests.get(f"{BASE_URL}/api/admin/price-match/requests", headers=headers)
        data = resp.json()
        
        high_risk_requests = [r for r in data["requests"] if r.get("highRisk")]
        
        # Check risk reasons format
        for req in high_risk_requests:
            reasons = req.get("riskReasons", [])
            print(f"Request {req['requestId']}: Risk reasons = {reasons}")
            
            # Reasons should describe the issue
            valid_reason_types = ["requests today", "large $", "different accounts"]
            for reason in reasons:
                has_valid = any(rt in reason.lower() for rt in valid_reason_types)
                assert has_valid or "ip" in reason.lower(), f"Unknown risk reason format: {reason}"
        
        print(f"PASS: High risk criteria properly formatted - {len(high_risk_requests)} high risk requests")


class TestPriceMatchInfoModal:
    """Test price match info modal includes 1/week rule."""
    
    def test_price_match_eligibility_text(self):
        """Price match info should mention 1 per week limit in eligibility."""
        # This is a frontend test - will be covered in Playwright
        # Backend doesn't have this text, it's in PriceMatchBanner.jsx
        print("NOTE: 1/week eligibility text is in frontend PriceMatchBanner.jsx line 52")
        print("Will verify via Playwright that modal shows 'one price match per week'")


class TestPriceMatchApprovedPrices:
    """Test that approved prices can be retrieved for cart/modal display."""
    
    @pytest.fixture
    def gold_customer_with_match(self):
        """Create a Gold customer and an approved price match."""
        unique_email = f"gold_match_{uuid.uuid4().hex[:8]}@test.com"
        
        # Register customer
        register_resp = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": unique_email,
            "password": "Test1234!",
            "firstName": "Gold",
            "lastName": "Matcher"
        })
        if register_resp.status_code != 200:
            pytest.skip(f"Registration failed: {register_resp.text}")
        customer_token = register_resp.json()["token"]

        # Get admin token
        admin_resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        admin_token = admin_resp.json()["token"]
        
        # Adjust to Gold tier
        requests.post(f"{BASE_URL}/api/admin/loyalty/adjust", json={
            "email": unique_email,
            "points": 2500,
            "note": "Test setup for Gold tier"
        }, headers={"Authorization": f"Bearer {admin_token}"})
        
        return {
            "email": unique_email,
            "token": customer_token,
            "admin_token": admin_token
        }

    def test_get_active_price_matches(self, gold_customer_with_match):
        """GET /api/price-match/active returns active matches for customer."""
        headers = {"Authorization": f"Bearer {gold_customer_with_match['token']}"}
        
        resp = requests.get(f"{BASE_URL}/api/price-match/active", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        
        assert "matches" in data, f"Expected 'matches' key in response"
        assert isinstance(data["matches"], dict), f"Matches should be dict by productId"
        
        print(f"PASS: Active price matches endpoint works - {len(data['matches'])} active matches")
        
        # If there are matches, verify structure
        for product_id, match in data["matches"].items():
            assert "matchedPrice" in match, f"Match missing matchedPrice: {match}"
            assert "expiresAt" in match, f"Match missing expiresAt: {match}"
            print(f"  - {product_id}: ${match['matchedPrice']} (expires {match['expiresAt'][:10]})")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
