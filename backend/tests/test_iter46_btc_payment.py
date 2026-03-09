"""
Test suite for BTC payment features (iteration 46)
- GET /api/btc-price returns valid btcPrice and address
- POST /api/orders creates an order with btcPayment object
- POST /api/orders/{order_id}/retry-payment refreshes BTC payment info
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
BTC_ADDRESS = "3PovuoNcr7rVcY5xqehLr32acjLATcXED7"


class TestBTCPriceEndpoint:
    """Tests for GET /api/btc-price endpoint"""
    
    def test_btc_price_returns_valid_response(self):
        """Verify BTC price endpoint returns btcPrice and address"""
        response = requests.get(f"{BASE_URL}/api/btc-price", timeout=30)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "btcPrice" in data, "Response missing btcPrice"
        assert "address" in data, "Response missing address"
        assert data["address"] == BTC_ADDRESS, f"Expected address {BTC_ADDRESS}, got {data['address']}"
        assert isinstance(data["btcPrice"], (int, float)), "btcPrice should be numeric"
        assert data["btcPrice"] > 0, "btcPrice should be positive"
        print(f"BTC price: ${data['btcPrice']:,.2f}, Address: {data['address']}")


class TestOrderCreationWithBTCPayment:
    """Tests for POST /api/orders with BTC payment"""
    
    def test_create_order_returns_btc_payment_info(self):
        """Create order and verify btcPayment object in response"""
        test_email = f"test_btc_{uuid.uuid4().hex[:6]}@test.com"
        order_data = {
            "customer": {
                "email": test_email,
                "firstName": "BTC",
                "lastName": "TestUser",
                "phone": "555-123-4567"
            },
            "shipping": {
                "address": "123 Bitcoin Ave",
                "city": "Crypto City",
                "state": "California",
                "zipCode": "90210"
            },
            "items": [
                {
                    "productId": "bpc-157",
                    "name": "BPC-157",
                    "dosage": "5mg",
                    "price": 39.99,
                    "quantity": 2,
                    "isBulk": False
                }
            ],
            "subtotal": 79.98,
            "shippingCost": 15,
            "total": 94.98
        }
        
        response = requests.post(
            f"{BASE_URL}/api/orders",
            json=order_data,
            timeout=60  # BTC price fetch can take time
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data.get("success") == True, "Order creation should return success=True"
        assert "orderId" in data, "Response missing orderId"
        assert data["orderId"].startswith("RPL-"), f"orderId should start with RPL-, got {data['orderId']}"
        
        # Verify btcPayment object
        assert "btcPayment" in data, "Response missing btcPayment object"
        btc = data["btcPayment"]
        assert btc is not None, "btcPayment should not be None"
        
        assert "address" in btc, "btcPayment missing address"
        assert btc["address"] == BTC_ADDRESS, f"Expected address {BTC_ADDRESS}"
        
        assert "btcAmount" in btc, "btcPayment missing btcAmount"
        assert isinstance(btc["btcAmount"], float), "btcAmount should be float"
        assert btc["btcAmount"] > 0, "btcAmount should be positive"
        
        assert "btcPrice" in btc, "btcPayment missing btcPrice"
        assert btc["btcPrice"] > 0, "btcPrice should be positive"
        
        assert "usdAmount" in btc, "btcPayment missing usdAmount"
        assert "qrCode" in btc, "btcPayment missing qrCode (base64 QR)"
        assert len(btc["qrCode"]) > 100, "qrCode should be a valid base64 string"
        
        print(f"Order {data['orderId']} created with BTC payment:")
        print(f"  USD: ${btc['usdAmount']:.2f}")
        print(f"  BTC: {btc['btcAmount']} @ ${btc['btcPrice']:,.2f}/BTC")
        print(f"  Address: {btc['address']}")
        
        return data["orderId"]
    
    def test_create_order_with_free_shipping(self):
        """Create order over $150 threshold for free shipping"""
        test_email = f"test_freeship_{uuid.uuid4().hex[:6]}@test.com"
        order_data = {
            "customer": {
                "email": test_email,
                "firstName": "FreeShip",
                "lastName": "TestUser",
                "phone": "555-999-8888"
            },
            "shipping": {
                "address": "456 Free Ship Lane",
                "city": "Savings City",
                "state": "Texas",
                "zipCode": "75001"
            },
            "items": [
                {
                    "productId": "bpc-157",
                    "name": "BPC-157",
                    "dosage": "5mg",
                    "price": 175.00,
                    "quantity": 1,
                    "isBulk": False
                }
            ],
            "subtotal": 175.00,
            "shippingCost": 0,
            "total": 175.00
        }
        
        response = requests.post(
            f"{BASE_URL}/api/orders",
            json=order_data,
            timeout=60
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert "btcPayment" in data, "Response missing btcPayment"
        assert data["btcPayment"] is not None, "btcPayment should not be None for free shipping order"
        print(f"Free shipping order created: {data['orderId']}")


class TestRetryPayment:
    """Tests for POST /api/orders/{order_id}/retry-payment endpoint"""
    
    def test_retry_payment_refreshes_btc_info(self):
        """Create order then refresh BTC payment info"""
        # First create an order
        test_email = f"test_retry_{uuid.uuid4().hex[:6]}@test.com"
        order_data = {
            "customer": {
                "email": test_email,
                "firstName": "Retry",
                "lastName": "TestUser",
                "phone": "555-777-6666"
            },
            "shipping": {
                "address": "789 Retry Road",
                "city": "Refresh City",
                "state": "Nevada",
                "zipCode": "89101"
            },
            "items": [
                {
                    "productId": "tb-500",
                    "name": "TB-500",
                    "dosage": "5mg",
                    "price": 49.99,
                    "quantity": 1,
                    "isBulk": False
                }
            ],
            "subtotal": 49.99,
            "shippingCost": 15,
            "total": 64.99
        }
        
        create_response = requests.post(
            f"{BASE_URL}/api/orders",
            json=order_data,
            timeout=60
        )
        assert create_response.status_code == 200, f"Order creation failed: {create_response.text}"
        order_id = create_response.json()["orderId"]
        
        # Now retry payment
        retry_response = requests.post(
            f"{BASE_URL}/api/orders/{order_id}/retry-payment",
            timeout=30
        )
        assert retry_response.status_code == 200, f"Retry payment failed: {retry_response.text}"
        
        data = retry_response.json()
        assert data.get("success") == True, "retry-payment should return success=True"
        assert "btcPayment" in data, "retry-payment response missing btcPayment"
        
        btc = data["btcPayment"]
        assert btc["address"] == BTC_ADDRESS, "Address should match expected BTC address"
        assert btc["btcAmount"] > 0, "btcAmount should be positive"
        assert btc["btcPrice"] > 0, "btcPrice should be positive"
        assert "qrCode" in btc, "btcPayment should include qrCode"
        
        print(f"Payment refreshed for {order_id}: {btc['btcAmount']} BTC")
    
    def test_retry_payment_nonexistent_order(self):
        """Retry payment for non-existent order should return 404"""
        response = requests.post(
            f"{BASE_URL}/api/orders/RPL-NONEXIST/retry-payment",
            timeout=15
        )
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"


class TestOrderRetrieval:
    """Tests for GET /api/orders/{order_id} to verify BTC payment stored"""
    
    def test_get_order_contains_btc_payment(self):
        """Create order then GET it to verify btcPayment persisted"""
        test_email = f"test_get_{uuid.uuid4().hex[:6]}@test.com"
        order_data = {
            "customer": {
                "email": test_email,
                "firstName": "GetOrder",
                "lastName": "TestUser",
                "phone": "555-444-3333"
            },
            "shipping": {
                "address": "321 Get Order St",
                "city": "Fetch City",
                "state": "Arizona",
                "zipCode": "85001"
            },
            "items": [
                {
                    "productId": "semaglutide",
                    "name": "Semaglutide",
                    "dosage": "5mg",
                    "price": 129.99,
                    "quantity": 1,
                    "isBulk": False
                }
            ],
            "subtotal": 129.99,
            "shippingCost": 15,
            "total": 144.99
        }
        
        create_response = requests.post(
            f"{BASE_URL}/api/orders",
            json=order_data,
            timeout=60
        )
        assert create_response.status_code == 200
        order_id = create_response.json()["orderId"]
        
        # GET the order
        get_response = requests.get(f"{BASE_URL}/api/orders/{order_id}", timeout=15)
        assert get_response.status_code == 200, f"GET order failed: {get_response.text}"
        
        order = get_response.json()
        assert order["orderId"] == order_id
        assert order.get("paymentMethod") == "btc", "paymentMethod should be 'btc'"
        
        # Verify btcPayment stored in DB
        btc = order.get("btcPayment")
        assert btc is not None, "btcPayment should be stored in order"
        assert btc["address"] == BTC_ADDRESS
        assert btc["btcAmount"] > 0
        assert btc["btcPrice"] > 0
        
        print(f"Order {order_id} persisted with BTC payment: {btc['btcAmount']} BTC @ ${btc['btcPrice']:,.2f}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
