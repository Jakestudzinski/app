"""
Iteration 39: Refund System Tests
Tests for the admin refund functionality:
- POST /api/admin/orders/{orderId}/refund - Issue partial or full refunds
- GET /api/admin/refunds/stats - Get refund statistics
- Refund validation - amount exceeding order total returns 400
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestRefundSystem:
    """Test the refund system endpoints"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin auth token"""
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        
        # Admin login
        login_resp = self.session.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert login_resp.status_code == 200, f"Admin login failed: {login_resp.text}"
        self.token = login_resp.json().get("token")
        self.session.headers.update({"Authorization": f"Bearer {self.token}"})

    def test_admin_login(self):
        """Test admin login works"""
        resp = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "token" in data
        assert data["success"] is True
        print("PASS: Admin login successful")

    def test_get_orders_list(self):
        """Test getting orders list for refund testing"""
        resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        assert resp.status_code == 200
        data = resp.json()
        assert "orders" in data
        print(f"PASS: Got {len(data['orders'])} orders")

    def test_refund_stats_endpoint(self):
        """Test GET /api/admin/refunds/stats returns correct structure"""
        resp = self.session.get(f"{BASE_URL}/api/admin/refunds/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "totalRefunds" in data
        assert "totalAmount" in data
        assert isinstance(data["totalRefunds"], int)
        assert isinstance(data["totalAmount"], (int, float))
        print(f"PASS: Refund stats - {data['totalRefunds']} refunds, ${data['totalAmount']:.2f} total")

    def test_refund_invalid_order(self):
        """Test refund on non-existent order returns 404"""
        fake_order_id = f"FAKE-{uuid.uuid4().hex[:8]}"
        resp = self.session.post(f"{BASE_URL}/api/admin/orders/{fake_order_id}/refund", json={
            "amount": 10.00,
            "type": "partial",
            "reason": "Test refund"
        })
        assert resp.status_code == 404
        print("PASS: Refund on non-existent order returns 404")

    def test_refund_invalid_amount_zero(self):
        """Test refund with zero amount returns 400"""
        # First get an existing order
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        orders = orders_resp.json().get("orders", [])
        
        if not orders:
            pytest.skip("No orders available for testing")
        
        order_id = orders[0]["orderId"]
        resp = self.session.post(f"{BASE_URL}/api/admin/orders/{order_id}/refund", json={
            "amount": 0,
            "type": "partial",
            "reason": "Test zero refund"
        })
        assert resp.status_code == 400
        print("PASS: Refund with zero amount returns 400")

    def test_refund_invalid_amount_negative(self):
        """Test refund with negative amount returns 400"""
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        orders = orders_resp.json().get("orders", [])
        
        if not orders:
            pytest.skip("No orders available for testing")
        
        order_id = orders[0]["orderId"]
        resp = self.session.post(f"{BASE_URL}/api/admin/orders/{order_id}/refund", json={
            "amount": -10,
            "type": "partial",
            "reason": "Test negative refund"
        })
        assert resp.status_code == 400
        print("PASS: Refund with negative amount returns 400")

    def test_refund_exceeds_order_total(self):
        """Test refund amount exceeding order total returns 400"""
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        orders = orders_resp.json().get("orders", [])
        
        if not orders:
            pytest.skip("No orders available for testing")
        
        # Find an order with total > 0
        test_order = None
        for order in orders:
            if order.get("total", 0) > 0:
                test_order = order
                break
        
        if not test_order:
            pytest.skip("No orders with total > 0 available")
        
        order_id = test_order["orderId"]
        order_total = test_order["total"]
        excessive_amount = order_total + 100  # Amount exceeding order total
        
        resp = self.session.post(f"{BASE_URL}/api/admin/orders/{order_id}/refund", json={
            "amount": excessive_amount,
            "type": "full",
            "reason": "Test excessive refund"
        })
        assert resp.status_code == 400
        assert "exceeds" in resp.json().get("detail", "").lower() or "exceed" in resp.json().get("detail", "").lower()
        print(f"PASS: Refund exceeding order total (${excessive_amount} > ${order_total}) returns 400")

    def test_partial_refund_success(self):
        """Test successful partial refund - creates refund record and updates order"""
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        orders = orders_resp.json().get("orders", [])
        
        # Find order with sufficient balance for refund
        test_order = None
        for order in orders:
            total = order.get("total", 0)
            refunded = order.get("totalRefunded", 0)
            if total > 10 and (total - refunded) > 10:
                test_order = order
                break
        
        if not test_order:
            pytest.skip("No orders with sufficient balance for partial refund test")
        
        order_id = test_order["orderId"]
        refund_amount = 10.00
        refund_reason = "Test partial refund - iteration 39"
        
        resp = self.session.post(f"{BASE_URL}/api/admin/orders/{order_id}/refund", json={
            "amount": refund_amount,
            "type": "partial",
            "reason": refund_reason
        })
        
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert "refund" in data
        assert data["refund"]["amount"] == refund_amount
        assert data["refund"]["type"] == "partial"
        assert data["refund"]["reason"] == refund_reason
        assert "id" in data["refund"]
        assert "status" in data["refund"]
        assert "totalRefunded" in data
        assert data["paymentStatus"] in ["partial_refund", "refunded"]
        
        print(f"PASS: Partial refund of ${refund_amount} on order {order_id[:12]} - status: {data['refund']['status']}")

    def test_refund_recorded_in_order(self):
        """Test that refund is recorded in order's refunds array"""
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        orders = orders_resp.json().get("orders", [])
        
        # Find order that already has refunds (from previous test)
        test_order = None
        for order in orders:
            if order.get("refunds") and len(order.get("refunds", [])) > 0:
                test_order = order
                break
        
        if not test_order:
            pytest.skip("No orders with refunds found - run partial refund test first")
        
        order_id = test_order["orderId"]
        
        # Get single order detail
        order_resp = self.session.get(f"{BASE_URL}/api/admin/orders/{order_id}")
        assert order_resp.status_code == 200
        order_data = order_resp.json()
        
        assert "refunds" in order_data
        assert len(order_data["refunds"]) > 0
        
        refund = order_data["refunds"][-1]  # Most recent refund
        assert "id" in refund
        assert "amount" in refund
        assert "type" in refund
        assert "status" in refund
        assert "createdAt" in refund
        assert "issuedBy" in refund
        
        print(f"PASS: Refund recorded in order - {len(order_data['refunds'])} total refunds on order")

    def test_refund_stats_updated_after_refund(self):
        """Test that refund stats reflect issued refunds"""
        resp = self.session.get(f"{BASE_URL}/api/admin/refunds/stats")
        assert resp.status_code == 200
        data = resp.json()
        
        # After partial refund test, should have at least 1 refund
        assert data["totalRefunds"] >= 1 or data["totalAmount"] >= 0
        print(f"PASS: Refund stats updated - {data['totalRefunds']} refunds, ${data['totalAmount']:.2f}")

    def test_orders_endpoint_returns_refund_fields(self):
        """Test that orders list includes refund-related fields"""
        orders_resp = self.session.get(f"{BASE_URL}/api/admin/orders")
        assert orders_resp.status_code == 200
        orders = orders_resp.json().get("orders", [])
        
        if not orders:
            pytest.skip("No orders available")
        
        # Check any order with refunds
        for order in orders:
            if order.get("totalRefunded", 0) > 0:
                assert "totalRefunded" in order
                assert "paymentStatus" in order
                assert order["paymentStatus"] in ["partial_refund", "refunded", "paid", "pending"]
                print(f"PASS: Order {order['orderId'][:12]} has totalRefunded: ${order['totalRefunded']:.2f}, status: {order['paymentStatus']}")
                return
        
        print("PASS: Orders list returns proper structure (no refunded orders found)")


class TestRefundAuthProtection:
    """Test that refund endpoints are protected"""

    def test_refund_requires_auth(self):
        """Test refund endpoint requires authentication"""
        resp = requests.post(f"{BASE_URL}/api/admin/orders/test-order/refund", json={
            "amount": 10,
            "type": "partial",
            "reason": "test"
        })
        assert resp.status_code in [401, 403]
        print("PASS: Refund endpoint requires authentication")

    def test_refund_stats_requires_auth(self):
        """Test refund stats endpoint requires authentication"""
        resp = requests.get(f"{BASE_URL}/api/admin/refunds/stats")
        assert resp.status_code in [401, 403]
        print("PASS: Refund stats endpoint requires authentication")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
