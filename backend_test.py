import requests
import sys
from datetime import datetime

class PeptideAPITester:
    def __init__(self, base_url="https://peptide-shop-preview.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_order_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                if response.status_code == 200:
                    print(f"   Response: {response.json()}")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                if response.text:
                    print(f"   Response: {response.text}")

            return success, response.json() if success and response.content else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "api/",
            200
        )
        return success

    def test_status_endpoints(self):
        """Test status check endpoints"""
        # Test GET status endpoint (should work even if empty)
        success1, _ = self.run_test(
            "GET Status Checks",
            "GET",
            "api/status",
            200
        )
        
        # Test POST status endpoint
        success2, response = self.run_test(
            "POST Status Check",
            "POST",
            "api/status",
            200,
            data={"client_name": f"test_client_{datetime.now().strftime('%H%M%S')}"}
        )
        
        return success1 and success2

    def test_newsletter_subscription(self):
        """Test newsletter subscription endpoint"""
        success, response = self.run_test(
            "Newsletter Subscription",
            "POST",
            "api/newsletter/subscribe",
            200,
            data={"email": f"test_{datetime.now().strftime('%H%M%S')}@example.com"}
        )
        return success

    def test_create_order(self):
        """Test creating an order (main shopping cart functionality)"""
        order_data = {
            "customer": {
                "email": "test@example.com",
                "firstName": "Test",
                "lastName": "Customer",  
                "phone": "(555) 123-4567"
            },
            "shipping": {
                "address": "123 Test Street",
                "apartment": "Apt 1",
                "city": "Test City",
                "state": "California", 
                "zipCode": "90210"
            },
            "items": [
                {
                    "productId": "test-peptide-1",
                    "name": "Test Peptide Alpha",
                    "dosage": "5mg",
                    "price": 99.99,
                    "quantity": 2,
                    "isBulk": False,
                    "bulkQty": 1
                }
            ],
            "subtotal": 199.98,
            "shipping": 15.00,
            "total": 214.98
        }
        
        success, response = self.run_test(
            "Create Order (Shopping Cart)",
            "POST",
            "api/orders",
            200,
            data=order_data
        )
        
        if success and response.get('orderId'):
            self.created_order_id = response['orderId']
            print(f"   Order ID created: {self.created_order_id}")
            
        return success

    def test_get_orders(self):
        """Test getting all orders"""
        success, response = self.run_test(
            "Get All Orders",
            "GET", 
            "api/orders",
            200
        )
        
        if success:
            count = response.get('count', 0)
            print(f"   Found {count} orders in database")
            
        return success

    def test_get_specific_order(self):
        """Test getting a specific order by ID"""
        if not self.created_order_id:
            print("\n🔍 Testing Get Specific Order...")
            print("❌ Failed - No order ID available (create order test failed)")
            self.tests_run += 1
            return False
            
        success, response = self.run_test(
            f"Get Order by ID ({self.created_order_id})",
            "GET",
            f"api/orders/{self.created_order_id}",
            200
        )
        
        if success:
            order_status = response.get('status', 'N/A')
            payment_status = response.get('paymentStatus', 'N/A')
            print(f"   Order Status: {order_status}, Payment: {payment_status}")
            
        return success

def main():
    print("🧪 Starting Red Pepper Labs Backend API Tests")
    print("=" * 50)
    
    # Setup
    tester = PeptideAPITester()

    # Run basic connectivity tests
    if not tester.test_root_endpoint():
        print("❌ Root endpoint failed, this is critical for basic functionality")
        print(f"\n📊 Tests passed: {tester.tests_passed}/{tester.tests_run}")
        return 1

    # Test template functionality
    tester.test_status_endpoints()
    tester.test_newsletter_subscription()
    
    # Test SHOPPING CART CORE functionality
    print(f"\n🛒 Testing Shopping Cart & Orders API...")
    tester.test_create_order()
    tester.test_get_orders()
    tester.test_get_specific_order()
        
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Backend Shopping Cart Tests: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("✅ All backend APIs working correctly")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())