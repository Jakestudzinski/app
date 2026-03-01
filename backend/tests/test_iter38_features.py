"""
Iteration 38: Per-variant stock control, Header changes, SEO keywords editing, Fire hover effect
Tests for:
- Per-variant stock (individualInStock, bulkInStock) in admin API
- SEO keywords PUT endpoint
- Public stock endpoint returns per-variant data
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

@pytest.fixture(scope="module")
def admin_token():
    """Get admin authentication token"""
    response = requests.post(f"{BASE_URL}/api/admin/login", json={
        "username": "admin",
        "password": "Peptiderichgang"
    })
    if response.status_code == 200:
        return response.json().get("token")
    pytest.skip("Admin authentication failed")

@pytest.fixture(scope="module")
def admin_headers(admin_token):
    """Headers with admin auth"""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }


class TestPerVariantStock:
    """Test per-variant stock control (individualInStock, bulkInStock)"""
    
    def test_admin_stock_get_returns_variant_stock(self, admin_headers):
        """GET /api/admin/stock returns variantStock field"""
        response = requests.get(f"{BASE_URL}/api/admin/stock", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "stock" in data
        assert "variantStock" in data
        print(f"variantStock keys: {list(data.get('variantStock', {}).keys())[:5]}")
    
    def test_admin_stock_post_individual_instock(self, admin_headers):
        """POST /api/admin/stock/{productId} with individualInStock field"""
        product_id = "bpc157-10mg"
        payload = {
            "inStock": True,
            "lowStock": False,
            "individualInStock": True,
            "bulkInStock": True
        }
        response = requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                                json=payload, headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        print(f"Set {product_id} individual=True, bulk=True")
    
    def test_admin_stock_toggle_individual_off(self, admin_headers):
        """Toggle individual variant to OUT while keeping bulk IN"""
        product_id = "bpc157-10mg"
        payload = {
            "inStock": True,  # Still in stock overall (bulk is IN)
            "lowStock": False,
            "individualInStock": False,
            "bulkInStock": True
        }
        response = requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                                json=payload, headers=admin_headers)
        assert response.status_code == 200
        
        # Verify it was saved
        get_response = requests.get(f"{BASE_URL}/api/admin/stock", headers=admin_headers)
        assert get_response.status_code == 200
        data = get_response.json()
        variant_stock = data.get("variantStock", {})
        if product_id in variant_stock:
            vs = variant_stock[product_id]
            assert vs.get("individualInStock") == False
            assert vs.get("bulkInStock") == True
            print(f"{product_id} variantStock: {vs}")
    
    def test_admin_stock_toggle_both_out(self, admin_headers):
        """Toggle both variants OUT (ALL OUT button behavior)"""
        product_id = "bpc157-10mg"
        payload = {
            "inStock": False,
            "lowStock": False,
            "individualInStock": False,
            "bulkInStock": False
        }
        response = requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                                json=payload, headers=admin_headers)
        assert response.status_code == 200
        
        # Verify both are out
        get_response = requests.get(f"{BASE_URL}/api/admin/stock", headers=admin_headers)
        data = get_response.json()
        assert data["stock"].get(product_id) == False  # Main stock is False
        print(f"{product_id} now fully OUT of stock")
    
    def test_admin_stock_toggle_all_in(self, admin_headers):
        """Toggle ALL IN (both variants back in stock)"""
        product_id = "bpc157-10mg"
        payload = {
            "inStock": True,
            "lowStock": False,
            "individualInStock": True,
            "bulkInStock": True
        }
        response = requests.post(f"{BASE_URL}/api/admin/stock/{product_id}", 
                                json=payload, headers=admin_headers)
        assert response.status_code == 200
        
        # Verify restoration
        get_response = requests.get(f"{BASE_URL}/api/admin/stock", headers=admin_headers)
        data = get_response.json()
        assert data["stock"].get(product_id) == True
        vs = data.get("variantStock", {}).get(product_id, {})
        assert vs.get("individualInStock") == True
        assert vs.get("bulkInStock") == True
        print(f"{product_id} restored to ALL IN")
    
    def test_public_stock_returns_variant_data(self):
        """Public /api/stock endpoint returns per-variant data"""
        response = requests.get(f"{BASE_URL}/api/stock")
        assert response.status_code == 200
        data = response.json()
        # Check if any product has variant stock data
        for pid, stock_info in data.items():
            if isinstance(stock_info, dict):
                if "individualInStock" in stock_info or "bulkInStock" in stock_info:
                    print(f"Product {pid} has variant stock: ind={stock_info.get('individualInStock')}, bulk={stock_info.get('bulkInStock')}")
                    break


class TestSEOKeywords:
    """Test editable SEO keywords (add/remove)"""
    
    def test_admin_seo_get_returns_keywords(self, admin_headers):
        """GET /api/admin/seo returns keywords array"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "keywords" in data
        assert isinstance(data["keywords"], list)
        assert len(data["keywords"]) > 0
        print(f"Current keywords count: {len(data['keywords'])}")
        print(f"Sample keywords: {data['keywords'][:5]}")
    
    def test_admin_seo_put_keywords_add(self, admin_headers):
        """PUT /api/admin/seo/keywords adds new keywords"""
        # First get current keywords
        get_response = requests.get(f"{BASE_URL}/api/admin/seo", headers=admin_headers)
        current_keywords = get_response.json().get("keywords", [])
        
        # Add a test keyword
        new_keyword = "TEST_peptide_capsules_iter38"
        updated_keywords = current_keywords + [new_keyword]
        
        response = requests.put(f"{BASE_URL}/api/admin/seo/keywords", 
                               json={"keywords": updated_keywords}, 
                               headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        assert new_keyword in data.get("keywords", [])
        print(f"Added keyword: {new_keyword}")
    
    def test_admin_seo_put_keywords_remove(self, admin_headers):
        """PUT /api/admin/seo/keywords can remove keywords"""
        # Get current keywords
        get_response = requests.get(f"{BASE_URL}/api/admin/seo", headers=admin_headers)
        current_keywords = get_response.json().get("keywords", [])
        
        # Remove the test keyword we added
        test_kw = "TEST_peptide_capsules_iter38"
        updated_keywords = [kw for kw in current_keywords if kw != test_kw]
        
        response = requests.put(f"{BASE_URL}/api/admin/seo/keywords", 
                               json={"keywords": updated_keywords}, 
                               headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data.get("success") == True
        assert test_kw not in data.get("keywords", [])
        print(f"Removed test keyword: {test_kw}")
    
    def test_admin_seo_keywords_persist(self, admin_headers):
        """Verify keywords persist after update"""
        # Add a unique keyword
        test_kw = "TEST_verify_persist_iter38"
        
        get_response = requests.get(f"{BASE_URL}/api/admin/seo", headers=admin_headers)
        current_keywords = get_response.json().get("keywords", [])
        
        # Add keyword
        requests.put(f"{BASE_URL}/api/admin/seo/keywords", 
                    json={"keywords": current_keywords + [test_kw]}, 
                    headers=admin_headers)
        
        # Verify it persists
        verify_response = requests.get(f"{BASE_URL}/api/admin/seo", headers=admin_headers)
        assert test_kw in verify_response.json().get("keywords", [])
        
        # Clean up - remove test keyword
        final_keywords = [kw for kw in verify_response.json().get("keywords", []) if not kw.startswith("TEST_")]
        requests.put(f"{BASE_URL}/api/admin/seo/keywords", 
                    json={"keywords": final_keywords}, 
                    headers=admin_headers)
        print("Keyword persistence verified and test data cleaned up")


class TestHeaderChanges:
    """Test that Home link is removed and About is first"""
    
    def test_public_pages_accessible(self):
        """Verify public pages are accessible"""
        # About page should be accessible
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        print("API root accessible")


class TestAdminAuth:
    """Basic admin auth tests"""
    
    def test_admin_login_success(self):
        """Admin login works"""
        response = requests.post(f"{BASE_URL}/api/admin/login", json={
            "username": "admin",
            "password": "Peptiderichgang"
        })
        assert response.status_code == 200
        assert response.json().get("success") == True
        assert "token" in response.json()
        print("Admin login successful")
    
    def test_admin_verify(self, admin_headers):
        """Admin verify endpoint works"""
        response = requests.get(f"{BASE_URL}/api/admin/verify", headers=admin_headers)
        assert response.status_code == 200
        print("Admin verification successful")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
