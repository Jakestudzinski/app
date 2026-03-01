"""
Iteration 37: Test Admin SEO Dashboard API and Features
- GET /api/admin/seo endpoint
- Google verification meta tag in index.html
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestAdminSEOEndpoint:
    """Tests for GET /api/admin/seo endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin auth token before tests"""
        response = requests.post(
            f"{BASE_URL}/api/admin/login",
            json={"username": "admin", "password": "Peptiderichgang"}
        )
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        self.token = response.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_admin_seo_endpoint_returns_200(self):
        """GET /api/admin/seo returns 200 OK"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("SUCCESS: GET /api/admin/seo returns 200")
    
    def test_admin_seo_returns_domain(self):
        """Response contains domain field"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "domain" in data, "Missing 'domain' field"
        assert data["domain"] == "https://redpep.shop", f"Wrong domain: {data['domain']}"
        print(f"SUCCESS: domain = {data['domain']}")
    
    def test_admin_seo_returns_sitemap_url(self):
        """Response contains sitemapUrl field"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "sitemapUrl" in data, "Missing 'sitemapUrl' field"
        assert "sitemap.xml" in data["sitemapUrl"], f"Invalid sitemapUrl: {data['sitemapUrl']}"
        print(f"SUCCESS: sitemapUrl = {data['sitemapUrl']}")
    
    def test_admin_seo_returns_robots_url(self):
        """Response contains robotsUrl field"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "robotsUrl" in data, "Missing 'robotsUrl' field"
        assert "robots.txt" in data["robotsUrl"], f"Invalid robotsUrl: {data['robotsUrl']}"
        print(f"SUCCESS: robotsUrl = {data['robotsUrl']}")
    
    def test_admin_seo_returns_google_verification(self):
        """Response contains googleVerification field with correct code"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        expected_code = "DBE7OF8QnS_ublRFWHPs3C1siM2qM69YDNvuDfY5Tyo"
        assert "googleVerification" in data, "Missing 'googleVerification' field"
        assert data["googleVerification"] == expected_code, f"Wrong code: {data['googleVerification']}"
        print(f"SUCCESS: googleVerification matches expected code")
    
    def test_admin_seo_returns_indexed_pages(self):
        """Response contains indexedPages count and pages array"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "indexedPages" in data, "Missing 'indexedPages' field"
        assert data["indexedPages"] == 10, f"Expected 10 indexed pages, got {data['indexedPages']}"
        assert "pages" in data, "Missing 'pages' array"
        assert len(data["pages"]) == 10, f"Expected 10 pages in array, got {len(data['pages'])}"
        print(f"SUCCESS: indexedPages = {data['indexedPages']}, pages array has {len(data['pages'])} items")
    
    def test_admin_seo_pages_have_required_fields(self):
        """Each page in pages array has path, title, priority, changefreq, status"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        required_fields = ["path", "title", "priority", "changefreq", "status"]
        for page in data["pages"]:
            for field in required_fields:
                assert field in page, f"Page missing '{field}': {page}"
        print(f"SUCCESS: All {len(data['pages'])} pages have required fields")
    
    def test_admin_seo_returns_schemas(self):
        """Response contains schemas array with 5 schema types"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "schemas" in data, "Missing 'schemas' array"
        assert len(data["schemas"]) == 5, f"Expected 5 schemas, got {len(data['schemas'])}"
        schema_types = [s["type"] for s in data["schemas"]]
        expected_types = ["Organization", "WebSite", "BreadcrumbList", "Product", "ItemList"]
        for expected in expected_types:
            found = any(expected in t for t in schema_types)
            assert found, f"Missing schema type containing '{expected}'"
        print(f"SUCCESS: schemas = {schema_types}")
    
    def test_admin_seo_returns_rich_snippets(self):
        """Response contains richSnippets array"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "richSnippets" in data, "Missing 'richSnippets' array"
        assert "productsWithReviews" in data, "Missing 'productsWithReviews' count"
        print(f"SUCCESS: productsWithReviews = {data['productsWithReviews']}, richSnippets has {len(data['richSnippets'])} items")
    
    def test_admin_seo_returns_keywords(self):
        """Response contains keywords array with expected count"""
        response = requests.get(f"{BASE_URL}/api/admin/seo", headers=self.headers)
        data = response.json()
        assert "keywords" in data, "Missing 'keywords' array"
        assert len(data["keywords"]) >= 10, f"Expected at least 10 keywords, got {len(data['keywords'])}"
        # Check for some expected keywords
        expected_keywords = ["BPC-157", "GHK-Cu", "research peptides"]
        for kw in expected_keywords:
            assert kw in data["keywords"], f"Missing expected keyword: {kw}"
        print(f"SUCCESS: keywords has {len(data['keywords'])} items")
    
    def test_admin_seo_requires_auth(self):
        """GET /api/admin/seo without auth returns 401 or 403"""
        response = requests.get(f"{BASE_URL}/api/admin/seo")
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print(f"SUCCESS: Endpoint requires authentication (returns {response.status_code})")


class TestGoogleVerificationMetaTag:
    """Test Google verification meta tag in frontend"""
    
    def test_index_html_has_google_verification_meta(self):
        """index.html contains google-site-verification meta tag"""
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200
        expected_meta = '<meta name="google-site-verification" content="DBE7OF8QnS_ublRFWHPs3C1siM2qM69YDNvuDfY5Tyo"'
        assert expected_meta in response.text, "Google verification meta tag not found in index.html"
        print("SUCCESS: Google verification meta tag found in index.html")
