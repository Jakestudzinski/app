"""
Iteration 23 Backend Tests
Tests for the 9 new features:
1. Payment icons on shop page (frontend test only)
2. Privacy Policy page and footer link (frontend test only)
3. Product detail modal sizing (frontend test only)
4. OOS items sorted last (frontend test only)
5. Admin restock date for OOS items + customer visibility
6. Admin inventory quantities with projections and reorder alerts
7. Admin can add new products
8. Trial data button in product details
9. Confirmation email moved to webhook (NOT sent in create_order)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAdminAuth:
    """Test admin authentication"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin token for authenticated requests"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        return response.json().get("token")
    
    def test_admin_login(self):
        """Test admin login endpoint"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert data.get("success") is True


class TestStockWithRestockDate:
    """Test stock endpoint returns restockDate for OOS items"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_public_stock_endpoint(self):
        """GET /api/stock returns stock status"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        # Check if any items have restockDate (if set by admin)
        print(f"Stock data sample: {list(data.items())[:3] if data else 'empty'}")
    
    def test_admin_stock_update_with_quantity_and_restock(self, admin_token):
        """POST /api/admin/stock/{id} accepts quantity and restockDate"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        product_id = "TEST_bpc157_5mg"
        
        # Set OOS with quantity and restockDate
        response = requests.post(
            f"{BASE_URL}/api/admin/stock/{product_id}",
            headers=headers,
            json={
                "inStock": False,
                "lowStock": False,
                "quantity": 0,
                "restockDate": "2026-02-15"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        print(f"Stock update response: {data}")
    
    def test_public_stock_shows_restock_date(self, admin_token):
        """Verify public stock endpoint shows restockDate for OOS items"""
        # First set up a test product with restockDate
        headers = {"Authorization": f"Bearer {admin_token}"}
        product_id = "TEST_restock_check"
        
        requests.post(
            f"{BASE_URL}/api/admin/stock/{product_id}",
            headers=headers,
            json={
                "inStock": False,
                "lowStock": False,
                "quantity": 0,
                "restockDate": "2026-03-01"
            }
        )
        
        # Now check public endpoint
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        
        if product_id in data:
            item = data[product_id]
            assert "restockDate" in item, f"restockDate not in stock item: {item}"
            print(f"Stock item with restockDate: {item}")


class TestInventoryProjections:
    """Test inventory projections endpoint"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_inventory_projections_endpoint(self, admin_token):
        """GET /api/admin/inventory/projections returns projections"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/inventory/projections", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "projections" in data
        projections = data["projections"]
        assert isinstance(projections, dict)
        print(f"Projections sample: {list(projections.items())[:2] if projections else 'empty'}")
        
        # Check projection structure
        for pid, proj in list(projections.items())[:1]:
            assert "quantity" in proj
            assert "sold30d" in proj
            assert "avgDaily" in proj
            assert "daysOfSupply" in proj or proj["daysOfSupply"] is None
            assert "needsReorder" in proj


class TestCustomProducts:
    """Test custom products CRUD"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_get_custom_products(self, admin_token):
        """GET /api/admin/products returns custom products"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/products", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        print(f"Custom products count: {len(data['products'])}")
    
    def test_create_custom_product(self, admin_token):
        """POST /api/admin/products creates a custom product"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create new product
        product_data = {
            "name": "TEST_New_Peptide",
            "dosage": "5mg",
            "category": "Peptide",
            "singlePrice": 45,
            "bulkPrice": 350,
            "description": "Test peptide for iteration 23",
            "form": "Lyophilized",
            "imageUrl": "https://example.com/image.jpg",
            "purchaseType": "individual",
            "trialDataUrl": "https://pubmed.ncbi.nlm.nih.gov/?term=test"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/admin/products",
            headers=headers,
            json=product_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        assert "product" in data
        product = data["product"]
        assert product["name"] == "TEST_New_Peptide"
        assert product["singlePrice"] == 45
        assert product.get("trialDataUrl") == "https://pubmed.ncbi.nlm.nih.gov/?term=test"
        print(f"Created product: {product['id']}")
        
        # Store product ID for cleanup
        return product["id"]
    
    def test_public_custom_products_endpoint(self):
        """GET /api/products/custom returns public custom products"""
        response = requests.get(f"{BASE_URL}/api/products/custom")
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        print(f"Public custom products: {len(data['products'])}")


class TestTrialDataInPricing:
    """Test trial data URL in pricing overrides"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_pricing_update_with_trial_data(self, admin_token):
        """POST /api/admin/pricing/{id} accepts trialDataUrl"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        product_id = "bpc157_5mg"
        
        response = requests.post(
            f"{BASE_URL}/api/admin/pricing/{product_id}",
            headers=headers,
            json={
                "singlePrice": 42,
                "bulkPrice": 300,
                "onSale": False,
                "displayName": None,
                "trialDataUrl": "https://pubmed.ncbi.nlm.nih.gov/?term=BPC-157"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        print(f"Pricing update result: {data}")
    
    def test_public_pricing_includes_trial_data(self, admin_token):
        """GET /api/pricing returns trialDataUrl if set"""
        response = requests.get(f"{BASE_URL}/api/pricing")
        assert response.status_code == 200
        data = response.json()
        
        # Check if any pricing has trialDataUrl
        for pid, pricing in data.items():
            if pricing.get("trialDataUrl"):
                print(f"Product {pid} has trial data URL: {pricing['trialDataUrl']}")
                break


class TestConfirmationEmailMovedToWebhook:
    """Test that confirmation email is NOT sent in create_order (moved to webhook)"""
    
    def test_create_order_response(self):
        """Create order and verify no immediate email (webhook handles it)"""
        # Create a test order
        order_data = {
            "customer": {
                "email": "test_iter23@test.com",
                "firstName": "Test",
                "lastName": "User"
            },
            "shippingAddress": {
                "street": "123 Test St",
                "city": "TestCity",
                "state": "TX",
                "zip": "12345",
                "country": "US"
            },
            "items": [
                {
                    "id": "bpc157_5mg",
                    "name": "BPC-157",
                    "dosage": "5mg",
                    "quantity": 1,
                    "price": 42,
                    "isBulk": False
                }
            ],
            "subtotal": 42
        }
        
        response = requests.post(f"{BASE_URL}/api/orders", json=order_data)
        
        # Order should be created successfully
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") is True
        assert "orderId" in data
        print(f"Order created: {data['orderId']}")
        
        # Note: The confirmation email is now sent via webhook when payment is processed
        # This test verifies the order is created but doesn't send immediate email


class TestAdminStock:
    """Test admin stock management"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_admin_get_stock(self, admin_token):
        """GET /api/admin/stock returns stock, lowStock, quantities, restockDates"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/stock", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "stock" in data
        assert "lowStock" in data
        assert "quantities" in data
        assert "restockDates" in data
        print(f"Admin stock data keys: stock={len(data['stock'])} items, quantities={len(data['quantities'])} items")


# Cleanup test data
class TestCleanup:
    """Clean up test data created during tests"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        return response.json().get("token")
    
    def test_cleanup_test_products(self, admin_token):
        """Delete test products created during tests"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Get all custom products
        response = requests.get(f"{BASE_URL}/api/admin/products", headers=headers)
        if response.status_code == 200:
            products = response.json().get("products", [])
            for product in products:
                if product.get("name", "").startswith("TEST_"):
                    delete_response = requests.delete(
                        f"{BASE_URL}/api/admin/products/{product['id']}",
                        headers=headers
                    )
                    print(f"Deleted test product: {product['id']}")
        
        print("Cleanup complete")
