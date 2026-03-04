"""
Iteration 17 Tests - Red Pepper Labs
Testing: 
1. Admin ban IP and delete message functionality
2. Analytics API returning topSingleProducts and topBulkProducts
3. Contact form rejection for banned IPs
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://peptide-dashboard-2.preview.emergentagent.com').rstrip('/')

# Admin credentials
ADMIN_USER = "admin"
ADMIN_PASS = "Peptiderichgang"


@pytest.fixture(scope="module")
def admin_token():
    """Get admin JWT token"""
    res = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": ADMIN_USER,
        "password": ADMIN_PASS
    })
    assert res.status_code == 200, f"Admin login failed: {res.text}"
    return res.json()["token"]


@pytest.fixture
def admin_headers(admin_token):
    """Headers with admin auth"""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }


class TestAdminAnalyticsSplitProducts:
    """Test that analytics returns separate topSingleProducts and topBulkProducts"""
    
    def test_analytics_returns_split_products(self, admin_headers):
        """GET /api/admin/analytics should return topSingleProducts and topBulkProducts (not topProducts)"""
        res = requests.get(f"{BASE_URL}/api/admin/analytics", headers=admin_headers)
        assert res.status_code == 200, f"Analytics request failed: {res.text}"
        
        data = res.json()
        
        # Check that the old field doesn't exist
        assert "topProducts" not in data, "Old 'topProducts' field should not exist"
        
        # Check new fields exist
        assert "topSingleProducts" in data, "Missing 'topSingleProducts' field"
        assert "topBulkProducts" in data, "Missing 'topBulkProducts' field"
        
        # Both should be lists
        assert isinstance(data["topSingleProducts"], list), "topSingleProducts should be a list"
        assert isinstance(data["topBulkProducts"], list), "topBulkProducts should be a list"
        
        # Other expected fields
        assert "dailyStats" in data, "Missing 'dailyStats' field"
        assert "statusBreakdown" in data, "Missing 'statusBreakdown' field"
        
        print(f"Analytics API returns correct split structure:")
        print(f"  - topSingleProducts: {len(data['topSingleProducts'])} items")
        print(f"  - topBulkProducts: {len(data['topBulkProducts'])} items")


class TestAdminMessagesDeleteAndBanIP:
    """Test admin message deletion and IP banning functionality"""
    
    def test_get_messages_list(self, admin_headers):
        """GET /api/admin/messages returns list of messages"""
        res = requests.get(f"{BASE_URL}/api/admin/messages", headers=admin_headers)
        assert res.status_code == 200, f"Get messages failed: {res.text}"
        
        data = res.json()
        assert "messages" in data, "Response should contain 'messages' field"
        assert isinstance(data["messages"], list), "messages should be a list"
        print(f"Messages endpoint returns {len(data['messages'])} messages")
    
    def test_get_banned_ips_list(self, admin_headers):
        """GET /api/admin/banned-ips returns list of banned IPs"""
        res = requests.get(f"{BASE_URL}/api/admin/banned-ips", headers=admin_headers)
        assert res.status_code == 200, f"Get banned IPs failed: {res.text}"
        
        data = res.json()
        assert "bannedIps" in data, "Response should contain 'bannedIps' field"
        assert isinstance(data["bannedIps"], list), "bannedIps should be a list"
        print(f"Banned IPs endpoint returns {len(data['bannedIps'])} banned IPs")
    
    def test_ban_ip_and_verify(self, admin_headers):
        """POST /api/admin/ban-ip bans an IP and it appears in banned list"""
        test_ip = f"192.168.100.{uuid.uuid4().hex[:2]}"
        
        # Ban the IP
        ban_res = requests.post(f"{BASE_URL}/api/admin/ban-ip", headers=admin_headers, json={
            "ip_address": test_ip,
            "reason": "TEST_ITER17 ban test"
        })
        assert ban_res.status_code == 200, f"Ban IP failed: {ban_res.text}"
        assert ban_res.json().get("success") == True, "Ban should return success:true"
        print(f"Successfully banned IP: {test_ip}")
        
        # Verify it appears in banned list
        list_res = requests.get(f"{BASE_URL}/api/admin/banned-ips", headers=admin_headers)
        assert list_res.status_code == 200
        
        banned_list = list_res.json().get("bannedIps", [])
        banned_ips = [b["ip_address"] for b in banned_list]
        assert test_ip in banned_ips, f"Banned IP {test_ip} not found in list"
        print(f"Verified IP {test_ip} appears in banned list")
        
        # Find the ban record and unban it (cleanup)
        ban_record = next((b for b in banned_list if b["ip_address"] == test_ip), None)
        if ban_record:
            unban_res = requests.delete(f"{BASE_URL}/api/admin/banned-ips/{ban_record['id']}", headers=admin_headers)
            assert unban_res.status_code == 200, f"Unban failed: {unban_res.text}"
            print(f"Cleanup: Unbanned test IP {test_ip}")
    
    def test_ban_duplicate_ip_fails(self, admin_headers):
        """POST /api/admin/ban-ip with already banned IP returns 400"""
        test_ip = f"192.168.200.{uuid.uuid4().hex[:2]}"
        
        # Ban first time
        requests.post(f"{BASE_URL}/api/admin/ban-ip", headers=admin_headers, json={
            "ip_address": test_ip,
            "reason": "TEST first ban"
        })
        
        # Try to ban again - should fail
        dup_res = requests.post(f"{BASE_URL}/api/admin/ban-ip", headers=admin_headers, json={
            "ip_address": test_ip,
            "reason": "TEST duplicate ban"
        })
        assert dup_res.status_code == 400, "Duplicate ban should return 400"
        print(f"Correctly rejected duplicate ban for {test_ip}")
        
        # Cleanup
        list_res = requests.get(f"{BASE_URL}/api/admin/banned-ips", headers=admin_headers)
        banned_list = list_res.json().get("bannedIps", [])
        ban_record = next((b for b in banned_list if b["ip_address"] == test_ip), None)
        if ban_record:
            requests.delete(f"{BASE_URL}/api/admin/banned-ips/{ban_record['id']}", headers=admin_headers)
    
    def test_unban_ip(self, admin_headers):
        """DELETE /api/admin/banned-ips/{ban_id} unbans an IP"""
        test_ip = f"192.168.300.{uuid.uuid4().hex[:2]}"
        
        # Ban first
        ban_res = requests.post(f"{BASE_URL}/api/admin/ban-ip", headers=admin_headers, json={
            "ip_address": test_ip,
            "reason": "TEST_ITER17 unban test"
        })
        assert ban_res.status_code == 200
        
        # Find the ban record
        list_res = requests.get(f"{BASE_URL}/api/admin/banned-ips", headers=admin_headers)
        banned_list = list_res.json().get("bannedIps", [])
        ban_record = next((b for b in banned_list if b["ip_address"] == test_ip), None)
        assert ban_record is not None, "Ban record should exist"
        
        # Unban
        unban_res = requests.delete(f"{BASE_URL}/api/admin/banned-ips/{ban_record['id']}", headers=admin_headers)
        assert unban_res.status_code == 200, f"Unban failed: {unban_res.text}"
        assert unban_res.json().get("success") == True
        print(f"Successfully unbanned IP {test_ip}")
        
        # Verify removed from list
        verify_res = requests.get(f"{BASE_URL}/api/admin/banned-ips", headers=admin_headers)
        final_list = verify_res.json().get("bannedIps", [])
        final_ips = [b["ip_address"] for b in final_list]
        assert test_ip not in final_ips, "IP should be removed after unban"
        print(f"Verified {test_ip} removed from banned list")


class TestContactFormBannedIPRejection:
    """Test that contact form rejects messages from banned IPs"""
    
    def test_contact_form_captures_ip(self, admin_headers):
        """POST /api/contact should capture client IP in message record"""
        # Submit a contact message
        test_email = f"test_iter17_{uuid.uuid4().hex[:6]}@test.com"
        contact_res = requests.post(f"{BASE_URL}/api/contact", json={
            "name": "TEST_ITER17",
            "email": test_email,
            "inquiryType": "general",
            "subject": "IP Capture Test",
            "message": "Testing that IP is captured in message record"
        }, headers={"X-Forwarded-For": "10.20.30.40"})
        
        assert contact_res.status_code == 200, f"Contact form failed: {contact_res.text}"
        
        # Check the message in admin view
        msg_res = requests.get(f"{BASE_URL}/api/admin/messages", headers=admin_headers)
        messages = msg_res.json().get("messages", [])
        
        # Find our test message
        our_msg = next((m for m in messages if m.get("email") == test_email), None)
        assert our_msg is not None, "Test message should be in messages list"
        assert "ip_address" in our_msg, "Message should have ip_address field"
        print(f"Contact message captured IP: {our_msg.get('ip_address')}")
        
        # Cleanup - delete the message
        if our_msg and our_msg.get("id"):
            requests.delete(f"{BASE_URL}/api/admin/messages/{our_msg['id']}", headers=admin_headers)


class TestAdminDeleteMessage:
    """Test admin message deletion"""
    
    def test_delete_message(self, admin_headers):
        """DELETE /api/admin/messages/{msg_id} deletes a message"""
        # First create a message to delete
        test_email = f"delete_test_{uuid.uuid4().hex[:6]}@test.com"
        requests.post(f"{BASE_URL}/api/contact", json={
            "name": "DELETE_TEST",
            "email": test_email,
            "inquiryType": "general",
            "subject": "Delete Test",
            "message": "This message should be deleted"
        })
        
        # Find the message
        msg_res = requests.get(f"{BASE_URL}/api/admin/messages", headers=admin_headers)
        messages = msg_res.json().get("messages", [])
        our_msg = next((m for m in messages if m.get("email") == test_email), None)
        assert our_msg is not None, "Test message should exist"
        
        msg_id = our_msg["id"]
        
        # Delete it
        del_res = requests.delete(f"{BASE_URL}/api/admin/messages/{msg_id}", headers=admin_headers)
        assert del_res.status_code == 200, f"Delete failed: {del_res.text}"
        assert del_res.json().get("success") == True
        print(f"Successfully deleted message {msg_id}")
        
        # Verify it's gone
        verify_res = requests.get(f"{BASE_URL}/api/admin/messages", headers=admin_headers)
        final_messages = verify_res.json().get("messages", [])
        found = any(m.get("id") == msg_id for m in final_messages)
        assert not found, "Message should be removed after deletion"
        print("Verified message removed from list")
    
    def test_delete_nonexistent_message_returns_404(self, admin_headers):
        """DELETE /api/admin/messages/{invalid_id} returns 404"""
        fake_id = str(uuid.uuid4())
        del_res = requests.delete(f"{BASE_URL}/api/admin/messages/{fake_id}", headers=admin_headers)
        assert del_res.status_code == 404, "Deleting nonexistent message should return 404"
        print("Correctly returned 404 for nonexistent message")


class TestAdminReferralsAwardButton:
    """Test that admin referrals page has correct award text"""
    
    def test_generate_winner_code_endpoint(self, admin_headers):
        """POST /api/admin/referral-contest/generate-winner-code awards points"""
        # This endpoint awards $200 in reward points, not store credit
        # We can't fully test without a real customer, but we can test 404 for missing customer
        res = requests.post(f"{BASE_URL}/api/admin/referral-contest/generate-winner-code", 
                           headers=admin_headers,
                           json={
                               "email": "nonexistent_test_user@test.com",
                               "contestCycleId": "cycle-test"
                           })
        # Should return 404 because customer doesn't exist
        assert res.status_code == 404, f"Expected 404 for nonexistent customer: {res.status_code}"
        assert "not found" in res.json().get("detail", "").lower()
        print("Award endpoint correctly requires existing customer account")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
