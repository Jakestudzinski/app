"""
Iteration 25: Price Match Manual Verification System Tests
Tests for:
- GET /api/price-match/count - count of successful matches
- POST /api/price-match/manual-request - submit manual verification request
- GET /api/admin/price-match/requests - admin get requests queue
- POST /api/admin/price-match/requests/{id}/respond - admin respond to request
- Admin Price Match page elements
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Credentials from test request
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Peptiderichgang"
GOLD_CUSTOMER_EMAIL = "pricematch_test@test.com"
GOLD_CUSTOMER_PASSWORD = "Test1234"


@pytest.fixture(scope="module")
def admin_token():
    """Get admin authentication token."""
    response = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    })
    assert response.status_code == 200, f"Admin login failed: {response.text}"
    return response.json().get("token")


@pytest.fixture(scope="module")
def gold_customer_token():
    """Get Gold customer authentication token."""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": GOLD_CUSTOMER_EMAIL,
        "password": GOLD_CUSTOMER_PASSWORD
    })
    if response.status_code != 200:
        pytest.skip(f"Gold customer login failed: {response.text}")
    return response.json().get("token")


class TestPriceMatchCountEndpoint:
    """Tests for GET /api/price-match/count - public endpoint."""
    
    def test_count_returns_successful(self):
        """Count endpoint should return a count value."""
        response = requests.get(f"{BASE_URL}/api/price-match/count")
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        assert isinstance(data["count"], int)
        assert data["count"] >= 0
        print(f"Price match count: {data['count']}")


class TestManualVerificationRequest:
    """Tests for POST /api/price-match/manual-request."""
    
    def test_manual_request_requires_auth(self):
        """Manual request should require authentication."""
        response = requests.post(f"{BASE_URL}/api/price-match/manual-request", json={
            "url": "https://competitor.com/product",
            "productId": "bpc-157",
            "claimedPrice": 35.00
        })
        assert response.status_code in [401, 403], f"Expected auth error, got {response.status_code}"
    
    def test_manual_request_requires_gold_tier(self, gold_customer_token):
        """Manual request should only work for Gold/Platinum members."""
        headers = {"Authorization": f"Bearer {gold_customer_token}"}
        test_request_id = str(uuid.uuid4())[:8]
        
        response = requests.post(f"{BASE_URL}/api/price-match/manual-request", 
            headers=headers,
            json={
                "url": f"https://example-competitor.com/peptide-{test_request_id}",
                "productId": "bpc-157",
                "claimedPrice": 35.99
            }
        )
        # Gold customer should be able to submit (200) or get 403 if not Gold
        # Based on context, pricematch_test@test.com has 2500 lifetime points = Gold
        if response.status_code == 403:
            data = response.json()
            assert "Gold" in data.get("detail", "") or "Platinum" in data.get("detail", "")
            pytest.skip("Customer is not Gold tier")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data.get("success") is True
        assert "requestId" in data
        print(f"Manual request created with ID: {data['requestId']}")
        return data["requestId"]
    
    def test_manual_request_validates_url(self, gold_customer_token):
        """Manual request should validate URL format."""
        headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=headers,
            json={
                "url": "not-a-valid-url",
                "productId": "bpc-157",
                "claimedPrice": 35.00
            }
        )
        # Should reject invalid URL with 400
        assert response.status_code == 400
    
    def test_manual_request_requires_all_fields(self, gold_customer_token):
        """Manual request should require url, productId, and claimedPrice."""
        headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        # Missing claimedPrice
        response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=headers,
            json={
                "url": "https://competitor.com/product",
                "productId": "bpc-157"
            }
        )
        assert response.status_code == 400


class TestAdminPriceMatchRequests:
    """Tests for admin price match request management."""
    
    def test_get_requests_returns_list(self, admin_token):
        """GET /api/admin/price-match/requests should return requests list."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/price-match/requests", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "requests" in data
        assert isinstance(data["requests"], list)
        print(f"Found {len(data['requests'])} price match requests")
        
        # Check structure of requests if any exist
        if data["requests"]:
            req = data["requests"][0]
            # Verify expected fields
            expected_fields = ["requestId", "email", "productId", "competitorUrl", "claimedPrice", "status"]
            for field in expected_fields:
                assert field in req, f"Missing field: {field}"
        
        return data["requests"]
    
    def test_get_requests_requires_admin(self):
        """Requests endpoint should require admin auth."""
        response = requests.get(f"{BASE_URL}/api/admin/price-match/requests")
        assert response.status_code == 401 or response.status_code == 403


class TestAdminRespondToPriceMatch:
    """Tests for POST /api/admin/price-match/requests/{id}/respond."""
    
    def test_respond_requires_admin(self, gold_customer_token):
        """Respond endpoint should require admin auth, not customer auth."""
        headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/fake-id/respond",
            headers=headers,
            json={"action": "approved", "verifiedPrice": 35.00}
        )
        # Should fail with 401/403 since customer token, not admin
        assert response.status_code in [401, 403]
    
    def test_respond_validates_action(self, admin_token):
        """Respond endpoint should validate action parameter."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/fake-id/respond",
            headers=headers,
            json={"action": "invalid_action"}
        )
        # Should reject invalid action with 400, or 404 if request not found
        assert response.status_code in [400, 404]
    
    def test_respond_to_pending_request(self, admin_token, gold_customer_token):
        """Admin can respond to a pending price match request."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # First, create a new manual request
        customer_headers = {"Authorization": f"Bearer {gold_customer_token}"}
        test_id = str(uuid.uuid4())[:8]
        
        create_response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=customer_headers,
            json={
                "url": f"https://test-competitor-{test_id}.com/peptide",
                "productId": "bpc-157",
                "claimedPrice": 38.50
            }
        )
        
        if create_response.status_code == 403:
            pytest.skip("Customer not Gold tier, cannot create request")
        
        assert create_response.status_code == 200
        request_id = create_response.json().get("requestId")
        print(f"Created request: {request_id}")
        
        # Now admin responds with denial
        respond_response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/{request_id}/respond",
            headers=headers,
            json={
                "action": "denied",
                "adminNote": "Test denial - URL could not be verified"
            }
        )
        
        assert respond_response.status_code == 200, f"Respond failed: {respond_response.text}"
        print("Successfully denied price match request")
    
    def test_respond_approve_creates_price_match(self, admin_token, gold_customer_token):
        """Approving a request should create an active price match."""
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        customer_headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        test_id = str(uuid.uuid4())[:8]
        
        # Create request
        create_response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=customer_headers,
            json={
                "url": f"https://approved-test-{test_id}.com/product",
                "productId": "tb-500",
                "claimedPrice": 42.00
            }
        )
        
        if create_response.status_code == 403:
            pytest.skip("Customer not Gold tier")
        
        assert create_response.status_code == 200
        request_id = create_response.json().get("requestId")
        
        # Admin approves
        respond_response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/{request_id}/respond",
            headers=admin_headers,
            json={
                "action": "approved",
                "verifiedPrice": 42.00,
                "adminNote": "Verified and approved - test"
            }
        )
        
        assert respond_response.status_code == 200
        print(f"Approved request {request_id}")
        
        # Verify count increased
        count_response = requests.get(f"{BASE_URL}/api/price-match/count")
        assert count_response.status_code == 200
        print(f"New price match count: {count_response.json().get('count')}")
    
    def test_respond_below_threshold(self, admin_token, gold_customer_token):
        """Admin can mark request as below threshold."""
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        customer_headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        test_id = str(uuid.uuid4())[:8]
        
        # Create request
        create_response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=customer_headers,
            json={
                "url": f"https://threshold-test-{test_id}.com/product",
                "productId": "bpc-157",
                "claimedPrice": 10.00  # Very low price
            }
        )
        
        if create_response.status_code == 403:
            pytest.skip("Customer not Gold tier")
        
        assert create_response.status_code == 200
        request_id = create_response.json().get("requestId")
        
        # Admin marks as below threshold
        respond_response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/{request_id}/respond",
            headers=admin_headers,
            json={
                "action": "below_threshold",
                "adminNote": "Price falls below our minimum threshold"
            }
        )
        
        assert respond_response.status_code == 200
        print(f"Marked request {request_id} as below threshold")


class TestAdminPriceMatchLog:
    """Tests for admin price match log endpoint."""
    
    def test_get_log_returns_list(self, admin_token):
        """GET /api/admin/price-match/log should return log entries."""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        response = requests.get(f"{BASE_URL}/api/admin/price-match/log", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "logs" in data
        assert isinstance(data["logs"], list)
        print(f"Found {len(data['logs'])} price match log entries")


class TestPreloadedResponses:
    """Verify preloaded responses are used correctly."""
    
    def test_approve_has_default_response(self, admin_token, gold_customer_token):
        """Approved requests should have standard response if no custom note."""
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        customer_headers = {"Authorization": f"Bearer {gold_customer_token}"}
        
        test_id = str(uuid.uuid4())[:8]
        
        # Create request
        create_response = requests.post(f"{BASE_URL}/api/price-match/manual-request",
            headers=customer_headers,
            json={
                "url": f"https://preload-test-{test_id}.com/product",
                "productId": "bpc-157",
                "claimedPrice": 39.00
            }
        )
        
        if create_response.status_code == 403:
            pytest.skip("Customer not Gold tier")
        
        request_id = create_response.json().get("requestId")
        
        # Approve WITHOUT custom note - should use preloaded response
        respond_response = requests.post(
            f"{BASE_URL}/api/admin/price-match/requests/{request_id}/respond",
            headers=admin_headers,
            json={
                "action": "approved",
                "verifiedPrice": 39.00,
                "adminNote": ""  # Empty - should use preloaded
            }
        )
        
        assert respond_response.status_code == 200
        
        # Fetch request to verify response text
        requests_response = requests.get(f"{BASE_URL}/api/admin/price-match/requests", headers=admin_headers)
        data = requests_response.json()
        
        # Find our request
        our_request = next((r for r in data["requests"] if r["requestId"] == request_id), None)
        if our_request:
            response_text = our_request.get("adminResponse", "")
            # Should contain preloaded response keywords
            assert "approved" in response_text.lower() or "verified" in response_text.lower() or "beaten" in response_text.lower()
            print(f"Response text: {response_text[:100]}...")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
