"""
Iteration 47: Payment Gateway (Stripe) Integration Tests
Tests the new payment gateway endpoints and order creation with payment method selection.

Features tested:
- POST /api/payment/create-intent - returns 503 when Stripe not configured (expected)
- PUT /api/payment/create-intent - returns 503 when Stripe not configured
- POST /api/payment/confirm-stripe-payment - marks order as paid
- POST /api/webhooks/payment-gateway - rejects unauthorized requests
- POST /api/orders with paymentMethod=stripe - creates order without btcPayment
- POST /api/orders with paymentMethod=btc - creates order with btcPayment
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestPaymentGatewayCreateIntent:
    """Tests for POST /api/payment/create-intent endpoint"""
    
    def test_create_intent_returns_503_when_unconfigured(self):
        """POST /api/payment/create-intent should return 503 when no Stripe keys configured"""
        response = requests.post(
            f"{BASE_URL}/api/payment/create-intent",
            json={
                "amount": 99.99,
                "customerEmail": "test@example.com",
                "customerName": "Test User"
            }
        )
        # Expected: 503 because PAYMENT_GATEWAY_SECRET is placeholder and STRIPE keys not set
        assert response.status_code == 503, f"Expected 503, got {response.status_code}: {response.text}"
        data = response.json()
        assert "detail" in data
        assert "not configured" in data["detail"].lower() or "payment" in data["detail"].lower()
        print(f"✓ create-intent correctly returns 503: {data['detail']}")


class TestPaymentGatewayUpdateIntent:
    """Tests for PUT /api/payment/create-intent endpoint"""
    
    def test_update_intent_returns_503_when_unconfigured(self):
        """PUT /api/payment/create-intent should return 503 when no Stripe keys configured"""
        response = requests.put(
            f"{BASE_URL}/api/payment/create-intent",
            json={
                "paymentIntentId": "pi_fake_intent_id",
                "amount": 149.99
            }
        )
        # Expected: 503 because payment gateway is not configured
        assert response.status_code == 503, f"Expected 503, got {response.status_code}: {response.text}"
        data = response.json()
        assert "detail" in data
        print(f"✓ update-intent correctly returns 503: {data['detail']}")


class TestPaymentGatewayWebhook:
    """Tests for POST /api/webhooks/payment-gateway endpoint"""
    
    def test_webhook_rejects_missing_secret(self):
        """POST /api/webhooks/payment-gateway should reject requests without x-gateway-secret header"""
        response = requests.post(
            f"{BASE_URL}/api/webhooks/payment-gateway",
            json={
                "event": "payment_intent.succeeded",
                "paymentIntentId": "pi_test",
                "status": "succeeded"
            }
        )
        assert response.status_code == 401, f"Expected 401, got {response.status_code}: {response.text}"
        print("✓ Webhook rejects request with no secret header (401)")
    
    def test_webhook_rejects_wrong_secret(self):
        """POST /api/webhooks/payment-gateway should reject requests with wrong x-gateway-secret"""
        response = requests.post(
            f"{BASE_URL}/api/webhooks/payment-gateway",
            headers={"x-gateway-secret": "wrong-secret-value"},
            json={
                "event": "payment_intent.succeeded",
                "paymentIntentId": "pi_test",
                "status": "succeeded"
            }
        )
        assert response.status_code == 401, f"Expected 401, got {response.status_code}: {response.text}"
        print("✓ Webhook rejects request with wrong secret header (401)")


class TestConfirmStripePayment:
    """Tests for POST /api/payment/confirm-stripe-payment endpoint"""
    
    def test_confirm_payment_404_for_nonexistent_order(self):
        """POST /api/payment/confirm-stripe-payment should return 404 for non-existent order"""
        response = requests.post(
            f"{BASE_URL}/api/payment/confirm-stripe-payment",
            json={
                "paymentIntentId": "pi_test_fake",
                "orderId": "RPL-NONEXISTENT"
            }
        )
        assert response.status_code == 404, f"Expected 404, got {response.status_code}: {response.text}"
        print("✓ confirm-stripe-payment returns 404 for non-existent order")
    
    def test_confirm_payment_marks_order_as_paid(self):
        """POST /api/payment/confirm-stripe-payment should mark existing order as paid"""
        # First, create an order with stripe payment method
        order_data = {
            "customer": {
                "email": f"TEST_stripe_confirm_{uuid.uuid4().hex[:6]}@test.com",
                "firstName": "Stripe",
                "lastName": "Tester",
                "phone": "555-1234"
            },
            "shipping": {
                "address": "123 Test St",
                "city": "Testville",
                "state": "California",
                "zipCode": "90210"
            },
            "items": [{
                "productId": "bpc157-10mg",
                "name": "BPC-157",
                "dosage": "10mg",
                "price": 40.00,
                "quantity": 1
            }],
            "subtotal": 40.00,
            "shippingCost": 15.00,
            "total": 55.00,
            "paymentMethod": "stripe"
        }
        
        create_resp = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert create_resp.status_code == 200, f"Failed to create order: {create_resp.text}"
        order_result = create_resp.json()
        order_id = order_result["orderId"]
        print(f"  Created order {order_id} with paymentMethod=stripe")
        
        # Verify order is unpaid
        get_resp = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_resp.status_code == 200
        order_data = get_resp.json()
        assert order_data.get("paymentStatus") == "unpaid"
        assert order_data.get("paymentMethod") == "stripe"
        print(f"  Verified order is unpaid with paymentMethod=stripe")
        
        # Now confirm the stripe payment
        confirm_resp = requests.post(
            f"{BASE_URL}/api/payment/confirm-stripe-payment",
            json={
                "paymentIntentId": f"pi_test_{uuid.uuid4().hex[:8]}",
                "orderId": order_id
            }
        )
        assert confirm_resp.status_code == 200, f"Confirm failed: {confirm_resp.text}"
        confirm_data = confirm_resp.json()
        assert confirm_data.get("success") is True
        print(f"  confirm-stripe-payment returned success=true")
        
        # Verify order is now marked as paid
        get_resp2 = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_resp2.status_code == 200
        order_updated = get_resp2.json()
        assert order_updated.get("paymentStatus") == "paid", f"Expected paid, got {order_updated.get('paymentStatus')}"
        assert order_updated.get("status") == "completed"
        print(f"✓ Order {order_id} marked as paid with status=completed")


class TestOrderPaymentMethods:
    """Tests for POST /api/orders with different payment methods"""
    
    def test_order_with_stripe_has_no_btc_payment(self):
        """POST /api/orders with paymentMethod=stripe should create order with btcPayment=null"""
        order_data = {
            "customer": {
                "email": f"TEST_stripe_order_{uuid.uuid4().hex[:6]}@test.com",
                "firstName": "Card",
                "lastName": "Payer",
                "phone": "555-5555"
            },
            "shipping": {
                "address": "456 Card Ave",
                "city": "Stripetown",
                "state": "Texas",
                "zipCode": "75001"
            },
            "items": [{
                "productId": "motsc-10mg",
                "name": "MOTS-C",
                "dosage": "10mg",
                "price": 40.00,
                "quantity": 2
            }],
            "subtotal": 80.00,
            "shippingCost": 15.00,
            "total": 95.00,
            "paymentMethod": "stripe"
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Failed to create order: {response.text}"
        result = response.json()
        
        assert result.get("success") is True
        assert result.get("orderId") is not None
        # For stripe payment method, btcPayment should be None/null
        assert result.get("btcPayment") is None, f"Expected btcPayment=null for stripe, got {result.get('btcPayment')}"
        print(f"✓ Order {result['orderId']} created with stripe, btcPayment is null")
        
        # Verify in DB via GET
        order_id = result["orderId"]
        get_resp = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_resp.status_code == 200
        order = get_resp.json()
        assert order.get("paymentMethod") == "stripe"
        # btcPayment should not be set on the order document either
        btc = order.get("btcPayment")
        assert btc is None or btc == {}, f"DB order btcPayment should be None/empty, got {btc}"
        print(f"✓ Order DB record confirms paymentMethod=stripe with no btcPayment")
    
    def test_order_with_btc_has_btc_payment(self):
        """POST /api/orders with paymentMethod=btc should create order with btcPayment info"""
        order_data = {
            "customer": {
                "email": f"TEST_btc_order_{uuid.uuid4().hex[:6]}@test.com",
                "firstName": "Bitcoin",
                "lastName": "User",
                "phone": "555-8888"
            },
            "shipping": {
                "address": "789 Crypto Lane",
                "city": "Blockchain City",
                "state": "Nevada",
                "zipCode": "89101"
            },
            "items": [{
                "productId": "bpc157-10mg",
                "name": "BPC-157",
                "dosage": "10mg",
                "price": 40.00,
                "quantity": 1
            }],
            "subtotal": 40.00,
            "shippingCost": 15.00,
            "total": 55.00,
            "paymentMethod": "btc"
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        assert response.status_code == 200, f"Failed to create order: {response.text}"
        result = response.json()
        
        assert result.get("success") is True
        assert result.get("orderId") is not None
        # For btc payment method, btcPayment should be present
        btc_payment = result.get("btcPayment")
        assert btc_payment is not None, "Expected btcPayment to be present for btc method"
        assert "address" in btc_payment, "btcPayment should have address"
        assert "btcAmount" in btc_payment, "btcPayment should have btcAmount"
        assert "btcPrice" in btc_payment, "btcPayment should have btcPrice"
        print(f"✓ Order {result['orderId']} created with btc, btcPayment present:")
        print(f"  - Address: {btc_payment['address'][:20]}...")
        print(f"  - BTC Amount: {btc_payment['btcAmount']}")
        print(f"  - BTC Price: ${btc_payment['btcPrice']:,.2f}")
        
        # Verify in DB via GET
        order_id = result["orderId"]
        get_resp = requests.get(f"{BASE_URL}/api/orders/{order_id}")
        assert get_resp.status_code == 200
        order = get_resp.json()
        assert order.get("paymentMethod") == "btc"
        assert order.get("btcPayment") is not None
        print(f"✓ Order DB record confirms paymentMethod=btc with btcPayment")


class TestHealthEndpoint:
    """Basic health check to verify backend is running"""
    
    def test_health_endpoint(self):
        """GET /api/health should return healthy status"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print(f"✓ Backend healthy: {data.get('db_name')}, {data.get('collections')} collections")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
