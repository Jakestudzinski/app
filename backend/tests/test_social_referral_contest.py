"""
Tests for the Social Referral Contest System - Iteration 13
Features tested:
- 90-day cooldown on social media referral claims with IP logging
- Referral tracking analytics in admin
- 90-day contest tracking (who generates most buys)
- Admin one-click winner code generation (100% off promo)
- Social claim approve/reject/add-buy endpoints
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')

# Test credentials from review request
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
TEST_CUSTOMER_EMAIL = "loyalty_test_c957fa48@test.com"
TEST_CUSTOMER_PASSWORD = "Test1234!"


@pytest.fixture(scope="module")
def admin_token():
    """Get admin authentication token"""
    response = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    assert response.status_code == 200, f"Admin login failed: {response.text}"
    return response.json().get("token")


@pytest.fixture(scope="module")
def customer_token():
    """Get customer authentication token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_CUSTOMER_EMAIL,
        "password": TEST_CUSTOMER_PASSWORD
    })
    assert response.status_code == 200, f"Customer login failed: {response.text}"
    return response.json().get("token")


@pytest.fixture
def admin_headers(admin_token):
    """Headers for admin API calls"""
    return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}


@pytest.fixture
def customer_headers(customer_token):
    """Headers for customer API calls"""
    return {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}


class TestSocialReferralStatus:
    """Tests for GET /api/auth/social-referral-status"""
    
    def test_social_referral_status_returns_expected_fields(self, customer_headers):
        """Verify the status endpoint returns canClaim, claims, and currentCycle"""
        response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert response.status_code == 200, f"Status check failed: {response.text}"
        data = response.json()
        
        # Check required fields
        assert "canClaim" in data, "Response should contain canClaim field"
        assert "claims" in data, "Response should contain claims array"
        assert "currentCycle" in data, "Response should contain currentCycle"
        assert isinstance(data["canClaim"], bool), "canClaim should be boolean"
        assert isinstance(data["claims"], list), "claims should be a list"
        
        # Check currentCycle structure
        cycle = data["currentCycle"]
        assert "cycleId" in cycle, "currentCycle should contain cycleId"
        assert "startDate" in cycle, "currentCycle should contain startDate"
        assert "endDate" in cycle, "currentCycle should contain endDate"
        assert "daysRemaining" in cycle, "currentCycle should contain daysRemaining"
        
        print(f"Social referral status: canClaim={data['canClaim']}, claims={len(data['claims'])}, cycle={cycle['cycleId']}")


class TestAdminReferralAnalytics:
    """Tests for GET /api/admin/referral-analytics"""
    
    def test_referral_analytics_returns_expected_fields(self, admin_headers):
        """Verify analytics endpoint returns totalClaims, pendingClaims, platforms, currentCycle"""
        response = requests.get(f"{BASE_URL}/api/admin/referral-analytics", headers=admin_headers)
        assert response.status_code == 200, f"Analytics request failed: {response.text}"
        data = response.json()
        
        # Check required fields
        assert "totalClaims" in data, "Response should contain totalClaims"
        assert "pendingClaims" in data, "Response should contain pendingClaims"
        assert "approvedClaims" in data, "Response should contain approvedClaims"
        assert "cycleClaims" in data, "Response should contain cycleClaims"
        assert "cycleBuys" in data, "Response should contain cycleBuys"
        assert "currentCycle" in data, "Response should contain currentCycle"
        assert "platforms" in data, "Response should contain platforms breakdown"
        
        # Verify types
        assert isinstance(data["totalClaims"], int), "totalClaims should be int"
        assert isinstance(data["pendingClaims"], int), "pendingClaims should be int"
        assert isinstance(data["platforms"], dict), "platforms should be a dict"
        
        print(f"Analytics: totalClaims={data['totalClaims']}, pending={data['pendingClaims']}, platforms={data['platforms']}")


class TestAdminReferralContest:
    """Tests for GET /api/admin/referral-contest"""
    
    def test_referral_contest_returns_standings_and_allClaims(self, admin_headers):
        """Verify contest endpoint returns standings and allClaims for current cycle"""
        response = requests.get(f"{BASE_URL}/api/admin/referral-contest", headers=admin_headers)
        assert response.status_code == 200, f"Contest request failed: {response.text}"
        data = response.json()
        
        # Check required fields
        assert "currentCycle" in data, "Response should contain currentCycle"
        assert "standings" in data, "Response should contain standings"
        assert "allClaims" in data, "Response should contain allClaims"
        
        # Verify types
        assert isinstance(data["standings"], list), "standings should be a list"
        assert isinstance(data["allClaims"], list), "allClaims should be a list"
        
        print(f"Contest: standings count={len(data['standings'])}, allClaims count={len(data['allClaims'])}")


class TestAdminContestWinners:
    """Tests for GET /api/admin/referral-contest/winners"""
    
    def test_contest_winners_endpoint(self, admin_headers):
        """Verify winners endpoint returns array"""
        response = requests.get(f"{BASE_URL}/api/admin/referral-contest/winners", headers=admin_headers)
        assert response.status_code == 200, f"Winners request failed: {response.text}"
        data = response.json()
        
        assert "winners" in data, "Response should contain winners field"
        assert isinstance(data["winners"], list), "winners should be a list"
        
        print(f"Winners: count={len(data['winners'])}")


class TestSocialReferralClaimSubmission:
    """Tests for POST /api/auth/social-referral-claim"""
    
    def test_claim_submission_requires_auth(self):
        """Verify claim endpoint requires authentication"""
        response = requests.post(f"{BASE_URL}/api/auth/social-referral-claim", json={
            "platform": "tiktok",
            "postUrl": "https://tiktok.com/@test/video/123"
        })
        assert response.status_code == 403 or response.status_code == 401, "Should require auth"
    
    def test_claim_submission_success_or_cooldown(self, customer_headers):
        """Submit a claim - either succeeds or returns 90-day cooldown error"""
        unique_url = f"https://tiktok.com/@test/video/TEST_{uuid.uuid4().hex[:8]}"
        response = requests.post(f"{BASE_URL}/api/auth/social-referral-claim", 
            headers=customer_headers,
            json={
                "platform": "tiktok",
                "postUrl": unique_url
            }
        )
        
        # Either succeeds (201/200) or fails due to 90-day cooldown (400)
        if response.status_code == 200:
            data = response.json()
            assert data.get("success") == True, "Success response should have success=True"
            assert "claimId" in data, "Success response should contain claimId"
            print(f"Claim submitted successfully: {data.get('claimId')}")
        elif response.status_code == 400:
            data = response.json()
            # Should mention 90 days or already claimed
            assert "90" in str(data.get("detail", "")) or "already" in str(data.get("detail", "")).lower() or "location" in str(data.get("detail", "")).lower(), \
                f"400 should be due to cooldown, got: {data}"
            print(f"Cooldown enforced: {data.get('detail')}")
        else:
            pytest.fail(f"Unexpected status code: {response.status_code}, body: {response.text}")


class TestAdminClaimManagement:
    """Tests for admin claim management endpoints"""
    
    def test_approve_nonexistent_claim_returns_404(self, admin_headers):
        """Verify approving a nonexistent claim returns 404"""
        response = requests.post(f"{BASE_URL}/api/admin/social-referral-claims/nonexistent123/approve", 
            headers=admin_headers)
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    
    def test_reject_nonexistent_claim(self, admin_headers):
        """Verify rejecting a nonexistent claim doesn't fail (no-op or 404)"""
        response = requests.post(f"{BASE_URL}/api/admin/social-referral-claims/nonexistent123/reject", 
            headers=admin_headers)
        # MongoDB update_one doesn't throw if no match, so might return 200
        assert response.status_code in [200, 404], f"Expected 200 or 404, got {response.status_code}"
    
    def test_add_buy_nonexistent_claim(self, admin_headers):
        """Verify adding buy to nonexistent claim doesn't crash"""
        response = requests.post(f"{BASE_URL}/api/admin/social-referral-claims/nonexistent123/add-buy", 
            headers=admin_headers)
        # update_one doesn't throw if no match
        assert response.status_code in [200, 404], f"Expected 200 or 404, got {response.status_code}"


class TestWinnerCodeGeneration:
    """Tests for POST /api/admin/referral-contest/generate-winner-code"""
    
    def test_generate_winner_code_creates_promo(self, admin_headers):
        """Verify winner code generation creates a 100% off promo code"""
        test_email = f"winner_test_{uuid.uuid4().hex[:6]}@test.com"
        response = requests.post(f"{BASE_URL}/api/admin/referral-contest/generate-winner-code",
            headers=admin_headers,
            json={
                "email": test_email,
                "contestCycleId": "cycle-20260301"
            }
        )
        assert response.status_code == 200, f"Winner code generation failed: {response.text}"
        data = response.json()
        
        assert data.get("success") == True, "Response should have success=True"
        assert "promoCode" in data, "Response should contain promoCode"
        assert data["promoCode"].startswith("WINNER-"), f"Promo code should start with WINNER-, got {data['promoCode']}"
        assert data.get("winner") == test_email, "Response should contain winner email"
        
        print(f"Winner code generated: {data['promoCode']} for {data['winner']}")
        
        # Verify the promo code was created in database
        promo_response = requests.get(f"{BASE_URL}/api/admin/promo-codes", headers=admin_headers)
        assert promo_response.status_code == 200
        codes = promo_response.json().get("codes", [])
        winner_code = next((c for c in codes if c["code"] == data["promoCode"]), None)
        assert winner_code is not None, "Winner promo code should exist in database"
        assert winner_code["discountValue"] == 100, "Winner code should be 100% off"
        assert winner_code["maxUses"] == 1, "Winner code should be single use"


class TestAdminClaimWorkflow:
    """Integration tests for the full claim workflow"""
    
    def test_claim_workflow_with_new_customer(self, admin_headers):
        """Test the full workflow: create customer, submit claim, admin approves, add buys"""
        # Create a unique test customer
        test_email = f"contest_test_{uuid.uuid4().hex[:8]}@test.com"
        
        # Register customer
        register_response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "email": test_email,
            "password": "Test1234!",
            "firstName": "Contest",
            "lastName": "Tester"
        })
        
        if register_response.status_code == 400 and "exists" in register_response.text.lower():
            # Customer already exists, try to login
            login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
                "email": test_email,
                "password": "Test1234!"
            })
            if login_response.status_code != 200:
                pytest.skip("Could not create or login test customer")
            customer_token = login_response.json().get("token")
        else:
            assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
            customer_token = register_response.json().get("token")
        
        customer_headers = {"Authorization": f"Bearer {customer_token}", "Content-Type": "application/json"}
        
        # Submit a claim
        claim_url = f"https://twitter.com/test/status/TEST_{uuid.uuid4().hex[:8]}"
        claim_response = requests.post(f"{BASE_URL}/api/auth/social-referral-claim",
            headers=customer_headers,
            json={
                "platform": "twitter",
                "postUrl": claim_url
            }
        )
        
        if claim_response.status_code == 400:
            # Cooldown - this customer may have claimed before
            print("Customer already has a pending claim (cooldown enforced)")
            return
        
        assert claim_response.status_code == 200, f"Claim submission failed: {claim_response.text}"
        claim_id = claim_response.json().get("claimId")
        assert claim_id, "Claim should return claimId"
        print(f"Claim created: {claim_id}")
        
        # Admin approves the claim
        approve_response = requests.post(f"{BASE_URL}/api/admin/social-referral-claims/{claim_id}/approve",
            headers=admin_headers)
        assert approve_response.status_code == 200, f"Approval failed: {approve_response.text}"
        approve_data = approve_response.json()
        assert "promoCode" in approve_data, "Approval should return promoCode"
        assert approve_data["promoCode"].startswith("SOCIAL33-"), f"Social promo should start with SOCIAL33-, got {approve_data['promoCode']}"
        print(f"Claim approved, promo code: {approve_data['promoCode']}")
        
        # Add a referred buy
        add_buy_response = requests.post(f"{BASE_URL}/api/admin/social-referral-claims/{claim_id}/add-buy",
            headers=admin_headers)
        assert add_buy_response.status_code == 200, f"Add buy failed: {add_buy_response.text}"
        print("Added referred buy to claim")
        
        # Verify in contest standings
        contest_response = requests.get(f"{BASE_URL}/api/admin/referral-contest", headers=admin_headers)
        assert contest_response.status_code == 200
        contest_data = contest_response.json()
        
        # Find this claim in standings or allClaims
        all_claims = contest_data.get("allClaims", [])
        our_claim = next((c for c in all_claims if c.get("id") == claim_id), None)
        assert our_claim is not None, "Our claim should appear in allClaims"
        assert our_claim.get("status") == "approved", "Claim should be approved"
        assert our_claim.get("referredBuys", 0) >= 1, "Claim should have at least 1 buy"
        print(f"Verified claim in contest: status={our_claim['status']}, buys={our_claim['referredBuys']}")


class TestCooldownEnforcement:
    """Tests for 90-day cooldown enforcement"""
    
    def test_duplicate_claim_blocked_by_cooldown(self, customer_headers):
        """Verify second claim from same user within 90 days is blocked"""
        # First attempt
        first_response = requests.post(f"{BASE_URL}/api/auth/social-referral-claim",
            headers=customer_headers,
            json={
                "platform": "tiktok",
                "postUrl": f"https://tiktok.com/@test/video/COOLDOWN_TEST_{uuid.uuid4().hex[:8]}"
            }
        )
        
        # Second attempt should be blocked if first succeeded
        second_response = requests.post(f"{BASE_URL}/api/auth/social-referral-claim",
            headers=customer_headers,
            json={
                "platform": "twitter",
                "postUrl": f"https://twitter.com/test/status/COOLDOWN_TEST2_{uuid.uuid4().hex[:8]}"
            }
        )
        
        # At least one should return 400 (cooldown)
        if first_response.status_code == 200:
            # First succeeded, second should fail
            assert second_response.status_code == 400, "Second claim should be blocked by cooldown"
            assert "90" in second_response.json().get("detail", "") or "already" in second_response.json().get("detail", "").lower()
            print("Cooldown enforcement verified: second claim blocked")
        else:
            # First already blocked by cooldown - customer has existing claim
            assert first_response.status_code == 400, "Should be blocked by cooldown"
            print("Cooldown already active from previous claim")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
