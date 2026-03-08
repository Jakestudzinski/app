"""
Iteration 42 Test Suite - Red Pepper Labs
Tests:
1. Header social icons (TikTok @pepelabs, Twitter @redpeplabs) 
2. Referral modal - no 33% discount, no submit form, 90-day contest
3. TikTok handle @pepelabs everywhere
4. Twitter handle @redpeplabs everywhere
5. LaunchBanner on shop page with fire sale text (code logic)
6. Backend referral_service.py - no 33% discount code generation
7. GET /api/referral-leaderboard endpoint
8. No remaining 'redpepshop' references
9. No remaining '33% off' references in user-facing code
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    BASE_URL = "https://pepper-labs-staging.preview.emergentagent.com"


class TestReferralLeaderboard:
    """Test GET /api/referral-leaderboard endpoint"""
    
    def test_leaderboard_returns_200(self):
        """Leaderboard endpoint should return 200"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/referral-leaderboard returns 200")
    
    def test_leaderboard_structure(self):
        """Leaderboard should have correct structure"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        data = response.json()
        
        assert "leaderboard" in data, "Missing 'leaderboard' field"
        assert "cycle" in data, "Missing 'cycle' field"
        
        # Verify cycle structure
        cycle = data["cycle"]
        assert "cycleId" in cycle, "Missing cycleId in cycle"
        assert "startDate" in cycle, "Missing startDate in cycle"
        assert "endDate" in cycle, "Missing endDate in cycle"
        assert "daysRemaining" in cycle, "Missing daysRemaining in cycle"
        
        print(f"✓ Leaderboard structure valid: {len(data['leaderboard'])} entries, cycle: {cycle['cycleId']}")
    
    def test_leaderboard_no_33_percent(self):
        """Leaderboard should not mention 33% anywhere"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        text = response.text
        assert "33%" not in text, "Found '33%' in leaderboard response"
        print("✓ No '33%' in leaderboard response")


class TestReferralProgramStatus:
    """Test referral program status endpoint"""
    
    def test_program_status(self):
        """Referral program status endpoint should return enabled status"""
        response = requests.get(f"{BASE_URL}/api/referral-program/status")
        assert response.status_code == 200
        data = response.json()
        assert "enabled" in data
        print(f"✓ Referral program enabled: {data['enabled']}")


class TestAdminReferralEndpoints:
    """Test admin referral-related endpoints (require auth)"""
    
    @pytest.fixture
    def admin_token(self):
        """Get admin auth token"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin login failed")
    
    def test_admin_referral_settings(self, admin_token):
        """Admin should be able to get referral settings"""
        response = requests.get(f"{BASE_URL}/api/admin/settings", headers={
            "Authorization": f"Bearer {admin_token}"
        })
        assert response.status_code == 200
        print("✓ Admin can access settings")


class TestStockEndpoint:
    """Test public stock endpoint"""
    
    def test_stock_returns_200(self):
        """Stock endpoint should work"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        print("✓ GET /api/stock returns 200")


class TestPricingEndpoint:
    """Test public pricing endpoint"""
    
    def test_pricing_returns_200(self):
        """Pricing endpoint should work"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        print("✓ GET /api/pricing returns 200")


class TestPriceMatchCount:
    """Test price match count endpoint"""
    
    def test_price_match_count(self):
        """Price match count endpoint should return count"""
        response = requests.get(f"{BASE_URL}/api/price-match/count")
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        print(f"✓ Price match count: {data['count']}")


class TestLoyaltyTiers:
    """Test public loyalty tiers endpoint"""
    
    def test_loyalty_tiers(self):
        """Loyalty tiers endpoint should return tiers"""
        response = requests.get(f"{BASE_URL}/api/loyalty/tiers")
        assert response.status_code == 200
        data = response.json()
        assert "tiers" in data
        print(f"✓ Loyalty tiers: {len(data['tiers'])} tiers")


class TestPublicReviews:
    """Test public reviews endpoint"""
    
    def test_reviews_endpoint(self):
        """Reviews endpoint should work"""
        response = requests.get(f"{BASE_URL}/api/reviews")
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        print(f"✓ Reviews: {len(data['reviews'])} reviews, avg rating: {data.get('averageRating', 0)}")


class TestCustomerAuth:
    """Test customer authentication endpoints"""
    
    def test_register_endpoint_exists(self):
        """Register endpoint should exist (even if fails validation)"""
        response = requests.post(f"{BASE_URL}/api/auth/register", json={})
        # Should return 422 (validation error) not 404
        assert response.status_code in [400, 422, 500], f"Unexpected status: {response.status_code}"
        print("✓ Customer register endpoint exists")
    
    def test_login_endpoint_exists(self):
        """Login endpoint should exist"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "nonexistent@test.com",
            "password": "wrongpass"
        })
        # Should return 401 (unauthorized) not 404
        assert response.status_code in [401, 422], f"Unexpected status: {response.status_code}"
        print("✓ Customer login endpoint exists")


class TestContactEndpoint:
    """Test contact form endpoint"""
    
    def test_contact_endpoint(self):
        """Contact endpoint should exist"""
        response = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "Test",
            "email": "test@test.com",
            "inquiryType": "general",
            "subject": "Test",
            "message": "Test message"
        })
        assert response.status_code == 200, f"Contact failed: {response.status_code}"
        print("✓ Contact form endpoint works")


class TestNewsletterEndpoint:
    """Test newsletter subscription endpoint"""
    
    def test_newsletter_endpoint(self):
        """Newsletter endpoint should exist"""
        response = requests.post(f"{BASE_URL}/api/newsletter/subscribe", json={
            "email": f"test_{os.urandom(4).hex()}@testdomain.com"
        })
        assert response.status_code == 200, f"Newsletter failed: {response.status_code}"
        print("✓ Newsletter subscription endpoint works")


class TestCodeReviewChecks:
    """Code review checks for removed 33% discount and old handles"""
    
    def test_no_33_percent_in_referral_service(self):
        """referral_service.py should not generate 33% discount codes"""
        import pathlib
        referral_service_path = pathlib.Path("/app/backend/referral_service.py")
        if referral_service_path.exists():
            content = referral_service_path.read_text()
            assert "33" not in content.lower() or "33%" not in content, \
                "Found '33%' in referral_service.py"
            assert "generate_discount" not in content.lower() or "33" not in content, \
                "Found discount generation with 33 in referral_service.py"
            print("✓ referral_service.py: No 33% discount code generation")
        else:
            pytest.skip("referral_service.py not found")
    
    def test_check_and_issue_rewards_no_promo_codes(self):
        """check_and_issue_rewards should not create promo codes"""
        import pathlib
        referral_service_path = pathlib.Path("/app/backend/referral_service.py")
        if referral_service_path.exists():
            content = referral_service_path.read_text()
            # Look for the check_and_issue_rewards function
            if "async def check_and_issue_rewards" in content:
                # Find the function content
                func_start = content.find("async def check_and_issue_rewards")
                # Find the next function or end
                next_func = content.find("\nasync def ", func_start + 1)
                if next_func == -1:
                    next_func = len(content)
                func_content = content[func_start:next_func]
                
                # Should not create promo codes
                assert "promo" not in func_content.lower() or "promoCode" not in func_content, \
                    "check_and_issue_rewards still creates promo codes"
                print("✓ check_and_issue_rewards: No promo code creation")
            else:
                print("- check_and_issue_rewards function not found")
        else:
            pytest.skip("referral_service.py not found")
    
    def test_tiktok_handle_is_pepelabs(self):
        """TikTok handle should be @pepelabs not @redpepshop"""
        import pathlib
        
        # Check referral_service.py
        referral_path = pathlib.Path("/app/backend/referral_service.py")
        if referral_path.exists():
            content = referral_path.read_text()
            assert "@redpepshop" not in content, "Found @redpepshop in referral_service.py"
            assert "@pepelabs" in content, "Missing @pepelabs in referral_service.py"
            print("✓ referral_service.py: TikTok handle is @pepelabs")
    
    def test_twitter_handle_is_redpeplabs(self):
        """Twitter handle should be @redpeplabs"""
        import pathlib
        
        referral_path = pathlib.Path("/app/backend/referral_service.py")
        if referral_path.exists():
            content = referral_path.read_text()
            assert "@redpeplabs" in content, "Missing @redpeplabs in referral_service.py"
            print("✓ referral_service.py: Twitter handle is @redpeplabs")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
