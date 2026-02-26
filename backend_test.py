import requests
import sys
from datetime import datetime

class SimpleAPITester:
    def __init__(self, base_url="https://peptide-vault.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0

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

def main():
    print("🧪 Starting Red Pepper Labs Backend API Tests")
    print("=" * 50)
    
    # Setup
    tester = SimpleAPITester()

    # Run basic template API tests
    if not tester.test_root_endpoint():
        print("❌ Root endpoint failed, this is critical for basic functionality")
        print(f"\n📊 Tests passed: {tester.tests_passed}/{tester.tests_run}")
        return 1

    if not tester.test_status_endpoints():
        print("❌ Status endpoints failed - template APIs not working")
        
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Backend Template Tests: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("✅ All backend template APIs working correctly")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())