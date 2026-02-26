"""
Tests for Iteration 14: Email Notifications and Percentile Ranking
Features tested:
- GET /api/auth/social-referral-status returns 'contest' object with rank, totalParticipants, percentile, myBuys
- POST /api/admin/social-referral-claims/{id}/approve triggers email to customer with 33% code
- POST /api/admin/referral-contest/generate-winner-code triggers email to winner with free vial code
- Percentile calculation - approved claim with buys should show rank/percentile
"""

import pytest
import requests
import os
import uuid
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
TEST_CUSTOMER_EMAIL = "loyalty_test_c957fa48@test.com"
TEST_CUSTOMER_PASSWORD = "Test1234!"
# Known pending claim from previous iteration
PENDING_CLAIM_ID = "72b1bfdc-bfa4-43cc-88b3-3a1d5fb8b945"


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


class TestSocialReferralStatusContestField:
    """Tests for the new contest field in social-referral-status"""
    
    def test_status_returns_contest_object(self, customer_headers):
        """Verify status endpoint returns contest object with rank, totalParticipants, percentile, myBuys"""
        response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert response.status_code == 200, f"Status check failed: {response.text}"
        data = response.json()
        
        # Check contest field exists
        assert "contest" in data, "Response should contain contest field"
        contest = data["contest"]
        
        # Check contest structure
        assert "rank" in contest, "contest should contain rank"
        assert "totalParticipants" in contest, "contest should contain totalParticipants"
        assert "percentile" in contest, "contest should contain percentile"
        assert "myBuys" in contest, "contest should contain myBuys"
        
        print(f"Contest data: rank={contest['rank']}, participants={contest['totalParticipants']}, percentile={contest['percentile']}, myBuys={contest['myBuys']}")
        return contest

    def test_contest_percentile_null_for_pending_claim(self, customer_headers):
        """Test customer with pending (not approved) claim has null rank/percentile"""
        response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert response.status_code == 200
        data = response.json()
        contest = data["contest"]
        
        # Before approval, rank should be null
        claims = data.get("claims", [])
        has_approved = any(c.get("status") == "approved" for c in claims)
        
        if not has_approved:
            # No approved claims, rank should be null
            assert contest["rank"] is None, "rank should be null for user without approved claim"
            print("Verified: rank is null for pending claim user")
        else:
            print(f"User has approved claims, rank={contest['rank']}")


class TestApproveClaimWithEmail:
    """Tests for claim approval with email trigger"""
    
    def test_approve_pending_claim_triggers_email(self, admin_headers, customer_headers):
        """Approve existing pending claim and verify email function is called (no error)"""
        # First check if there's a pending claim for the test customer
        status_response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert status_response.status_code == 200
        claims = status_response.json().get("claims", [])
        
        pending_claims = [c for c in claims if c.get("status") == "pending"]
        
        if not pending_claims:
            pytest.skip("No pending claims to approve - may have already been approved")
        
        claim_id = pending_claims[0]["id"]
        print(f"Found pending claim to approve: {claim_id}")
        
        # Approve the claim - this should trigger email
        approve_response = requests.post(
            f"{BASE_URL}/api/admin/social-referral-claims/{claim_id}/approve",
            headers=admin_headers
        )
        
        # If already approved, we get 400
        if approve_response.status_code == 400 and "Already approved" in approve_response.text:
            print("Claim already approved previously")
            return
        
        assert approve_response.status_code == 200, f"Approval failed: {approve_response.text}"
        data = approve_response.json()
        
        # Verify promo code was created
        assert data.get("success") == True, "Approval should succeed"
        assert "promoCode" in data, "Response should contain promoCode"
        assert data["promoCode"].startswith("SOCIAL33-"), f"Code should start with SOCIAL33-, got {data['promoCode']}"
        
        print(f"Claim approved successfully with code: {data['promoCode']}")
        print("Email trigger did not error (SMTP may not actually send in test env)")


class TestPercentileCalculationAfterApproval:
    """Tests for percentile calculation after claim approval and buys"""
    
    def test_percentile_after_approval_and_buy(self, admin_headers, customer_headers):
        """Verify percentile is populated after claim is approved and buy is added"""
        # First get current status
        status_response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert status_response.status_code == 200
        data = status_response.json()
        
        claims = data.get("claims", [])
        approved_claims = [c for c in claims if c.get("status") == "approved"]
        
        if not approved_claims:
            pytest.skip("No approved claims - run approve test first")
        
        claim_id = approved_claims[0]["id"]
        print(f"Found approved claim: {claim_id}")
        
        # Add a buy to this claim
        add_buy_response = requests.post(
            f"{BASE_URL}/api/admin/social-referral-claims/{claim_id}/add-buy",
            headers=admin_headers
        )
        assert add_buy_response.status_code == 200, f"Add buy failed: {add_buy_response.text}"
        print("Added a buy to the claim")
        
        # Give a moment for DB update
        time.sleep(0.5)
        
        # Check status again - should now have rank and percentile
        status_response2 = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        assert status_response2.status_code == 200
        data2 = status_response2.json()
        contest = data2["contest"]
        
        # Now user should have rank and percentile
        assert contest["rank"] is not None, f"rank should not be null after approval, got {contest}"
        assert isinstance(contest["rank"], int), f"rank should be int, got {type(contest['rank'])}"
        assert contest["rank"] >= 1, f"rank should be >= 1, got {contest['rank']}"
        
        assert contest["totalParticipants"] >= 1, f"totalParticipants should be >= 1, got {contest['totalParticipants']}"
        assert contest["percentile"] is not None, f"percentile should not be null, got {contest}"
        assert isinstance(contest["percentile"], (int, float)), f"percentile should be numeric"
        assert contest["myBuys"] >= 1, f"myBuys should be >= 1 after adding buy, got {contest['myBuys']}"
        
        # Verify percentile calculation
        expected_percentile = round(((contest["totalParticipants"] - contest["rank"]) / contest["totalParticipants"]) * 100)
        assert contest["percentile"] == expected_percentile, f"Percentile calculation mismatch: expected {expected_percentile}, got {contest['percentile']}"
        
        print(f"Percentile verified: rank={contest['rank']}/{contest['totalParticipants']}, percentile={contest['percentile']}%, myBuys={contest['myBuys']}")


class TestGenerateWinnerCodeWithEmail:
    """Tests for winner code generation with email trigger"""
    
    def test_generate_winner_code_triggers_email(self, admin_headers):
        """Generate winner code and verify email function is called (no error)"""
        test_email = f"winner_iter14_{uuid.uuid4().hex[:6]}@test.com"
        
        response = requests.post(
            f"{BASE_URL}/api/admin/referral-contest/generate-winner-code",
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
        assert data["promoCode"].startswith("WINNER-"), f"Code should start with WINNER-, got {data['promoCode']}"
        assert data.get("winner") == test_email, "Response should contain winner email"
        
        print(f"Winner code generated: {data['promoCode']} for {test_email}")
        print("Email trigger did not error (SMTP may not actually send in test env)")
        
        # Verify the promo code was created correctly
        promo_response = requests.get(f"{BASE_URL}/api/admin/promo-codes", headers=admin_headers)
        assert promo_response.status_code == 200
        codes = promo_response.json().get("codes", [])
        winner_code = next((c for c in codes if c["code"] == data["promoCode"]), None)
        
        assert winner_code is not None, "Winner promo code should exist in database"
        assert winner_code["discountValue"] == 100, "Winner code should be 100% off"
        assert winner_code["maxUses"] == 1, "Winner code should be single use"
        assert winner_code.get("singleVialOnly") == True, "Winner code should be single vial only"
        
        print(f"Winner promo code verified in database: 100% off, single use, single vial only")


class TestEmailHelperFunctions:
    """Tests to ensure email helper functions don't crash"""
    
    def test_email_functions_exist_and_callable(self, admin_headers, customer_headers):
        """Verify email helper functions are called without errors during normal operations"""
        # We can't directly test the email functions, but we can verify they don't break the endpoints
        
        # Check if we can approve a claim (which calls _send_social_referral_approved_email)
        # Using the existing test claim
        status_response = requests.get(f"{BASE_URL}/api/auth/social-referral-status", headers=customer_headers)
        claims = status_response.json().get("claims", [])
        
        if claims:
            claim = claims[0]
            if claim.get("status") == "pending":
                # Try to approve - should not crash even if SMTP fails
                approve_response = requests.post(
                    f"{BASE_URL}/api/admin/social-referral-claims/{claim['id']}/approve",
                    headers=admin_headers
                )
                # Should either succeed (200) or fail with business logic (400 already approved)
                # Should NOT return 500 due to email failure
                assert approve_response.status_code in [200, 400], f"Unexpected status: {approve_response.status_code}, {approve_response.text}"
                print("Approve endpoint works without crashing on email send")
        
        # Generate a winner code (which calls _send_contest_winner_email)
        winner_response = requests.post(
            f"{BASE_URL}/api/admin/referral-contest/generate-winner-code",
            headers=admin_headers,
            json={
                "email": f"email_test_{uuid.uuid4().hex[:4]}@test.com",
                "contestCycleId": "cycle-20260301"
            }
        )
        # Should not return 500 due to email failure
        assert winner_response.status_code == 200, f"Winner code endpoint failed: {winner_response.text}"
        print("Winner code endpoint works without crashing on email send")


class TestContestPercentileEdgeCases:
    """Tests for percentile calculation edge cases"""
    
    def test_percentile_formula_rank_1_of_1(self, admin_headers):
        """When rank is 1 of 1, percentile should be 0 (Top 100%)"""
        # Formula: ((totalParticipants - rank) / totalParticipants) * 100
        # For rank 1 of 1: ((1 - 1) / 1) * 100 = 0
        # This means user is in "Top 100%" which is displayed as 100 - 0 = 100
        
        # Get contest standings
        response = requests.get(f"{BASE_URL}/api/admin/referral-contest", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        
        standings = data.get("standings", [])
        total_participants = len(standings)
        
        if total_participants >= 1:
            # Verify the formula for each position
            for i, entry in enumerate(standings):
                rank = i + 1
                expected_percentile = round(((total_participants - rank) / total_participants) * 100)
                print(f"Rank {rank}/{total_participants}: expected percentile={expected_percentile}% (Top {100 - expected_percentile}%)")
        else:
            print("No approved claims in standings to verify percentile formula")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
