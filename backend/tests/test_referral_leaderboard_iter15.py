"""
Iteration 15: Test Referral Leaderboard API
- GET /api/referral-leaderboard - Public endpoint for top 3 referrers
- Email anonymization: first char + asterisks + last char + @domain
"""
import pytest
import requests
import os
import re

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestReferralLeaderboard:
    """Test the public referral leaderboard endpoint"""

    def test_leaderboard_endpoint_returns_200(self):
        """Verify leaderboard endpoint is accessible without auth"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: GET /api/referral-leaderboard returns 200")

    def test_leaderboard_response_structure(self):
        """Verify response contains leaderboard array and cycle object"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        # Check top-level structure
        assert "leaderboard" in data, "Response missing 'leaderboard' key"
        assert "cycle" in data, "Response missing 'cycle' key"
        assert isinstance(data["leaderboard"], list), "leaderboard should be a list"
        print("PASS: Response contains leaderboard array and cycle object")

    def test_leaderboard_entry_fields(self):
        """Verify each leaderboard entry has rank, email, buys, platform"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        if len(data["leaderboard"]) > 0:
            entry = data["leaderboard"][0]
            assert "rank" in entry, "Entry missing 'rank'"
            assert "email" in entry, "Entry missing 'email'"
            assert "buys" in entry, "Entry missing 'buys'"
            assert "platform" in entry, "Entry missing 'platform'"
            
            # Verify rank is 1 for first entry
            assert entry["rank"] == 1, f"First entry rank should be 1, got {entry['rank']}"
            # Verify buys is > 0 (leaderboard only shows entries with referredBuys > 0)
            assert entry["buys"] > 0, f"Buys should be > 0, got {entry['buys']}"
            print(f"PASS: Leaderboard entry has all fields: rank={entry['rank']}, email={entry['email']}, buys={entry['buys']}, platform={entry['platform']}")
        else:
            pytest.skip("No leaderboard entries to test")

    def test_email_anonymization_format(self):
        """Verify email is anonymized: first char + asterisks + last char + @domain"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        if len(data["leaderboard"]) > 0:
            email = data["leaderboard"][0]["email"]
            
            # Check email format: should contain @ and have asterisks
            assert "@" in email, f"Email should contain @, got: {email}"
            assert "*" in email, f"Email should be anonymized with asterisks, got: {email}"
            
            # Verify format: first_char + asterisks + last_char + @ + domain
            # Pattern: single char, asterisks, single char, @, domain
            pattern = r"^[a-zA-Z0-9]\*+[a-zA-Z0-9]?@[\w.]+$"
            assert re.match(pattern, email), f"Email format incorrect: {email}"
            print(f"PASS: Email is properly anonymized: {email}")
        else:
            pytest.skip("No leaderboard entries to test")

    def test_cycle_object_fields(self):
        """Verify cycle object contains required fields"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        cycle = data.get("cycle")
        assert cycle is not None, "Cycle object should not be None"
        
        required_fields = ["cycleId", "cycleNumber", "startDate", "endDate", "daysRemaining", "year"]
        for field in required_fields:
            assert field in cycle, f"Cycle missing field: {field}"
        
        # Verify daysRemaining is a number >= 0
        assert isinstance(cycle["daysRemaining"], int), "daysRemaining should be int"
        assert cycle["daysRemaining"] >= 0, "daysRemaining should be >= 0"
        
        print(f"PASS: Cycle object has all fields. Days remaining: {cycle['daysRemaining']}")

    def test_leaderboard_max_entries(self):
        """Verify leaderboard returns at most 3 entries"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["leaderboard"]) <= 3, f"Leaderboard should have max 3 entries, got {len(data['leaderboard'])}"
        print(f"PASS: Leaderboard has {len(data['leaderboard'])} entries (max 3)")

    def test_leaderboard_sorted_by_buys_descending(self):
        """Verify leaderboard entries are sorted by buys (highest first)"""
        response = requests.get(f"{BASE_URL}/api/referral-leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        if len(data["leaderboard"]) > 1:
            buys = [entry["buys"] for entry in data["leaderboard"]]
            assert buys == sorted(buys, reverse=True), "Leaderboard should be sorted by buys descending"
            print(f"PASS: Leaderboard sorted correctly: {buys}")
        else:
            print(f"PASS: Only {len(data['leaderboard'])} entry, sorting not applicable")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
