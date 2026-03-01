"""
Iteration 36: SEO Testing - sitemap.xml, robots.txt, and meta tag validation
Tests backend endpoints and validates SEO configuration for redpep.shop domain
"""
import pytest
import requests
import os
import xml.etree.ElementTree as ET

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSitemapXml:
    """Test GET /api/sitemap.xml endpoint"""
    
    def test_sitemap_returns_valid_xml(self):
        """Sitemap should return valid XML with proper content type"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert 'application/xml' in response.headers.get('Content-Type', ''), "Content-Type should be application/xml"
        
        # Parse XML to verify validity
        try:
            root = ET.fromstring(response.text)
            assert root is not None, "XML should parse successfully"
        except ET.ParseError as e:
            pytest.fail(f"Invalid XML: {e}")
    
    def test_sitemap_contains_correct_domain(self):
        """All URLs in sitemap should use https://redpep.shop domain"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200
        
        root = ET.fromstring(response.text)
        # Handle namespace in sitemap XML
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = root.findall('.//sm:loc', ns)
        
        assert len(urls) > 0, "Sitemap should contain URLs"
        
        for url_elem in urls:
            url = url_elem.text
            assert url.startswith('https://redpep.shop'), f"URL {url} should use https://redpep.shop domain"
    
    def test_sitemap_contains_all_public_pages(self):
        """Sitemap should include all main public pages"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200
        
        required_pages = [
            'https://redpep.shop/',
            'https://redpep.shop/shop',
            'https://redpep.shop/coa',
            'https://redpep.shop/about',
            'https://redpep.shop/contact',
            'https://redpep.shop/rewards',
            'https://redpep.shop/terms',
            'https://redpep.shop/privacy',
            'https://redpep.shop/track-order',
        ]
        
        sitemap_content = response.text
        for page in required_pages:
            assert page in sitemap_content, f"Sitemap should contain {page}"
    
    def test_sitemap_has_required_elements(self):
        """Each URL entry should have loc, lastmod, changefreq, and priority"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200
        
        root = ET.fromstring(response.text)
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        url_entries = root.findall('.//sm:url', ns)
        
        assert len(url_entries) >= 10, f"Should have at least 10 URL entries, got {len(url_entries)}"
        
        for url_entry in url_entries:
            loc = url_entry.find('sm:loc', ns)
            lastmod = url_entry.find('sm:lastmod', ns)
            changefreq = url_entry.find('sm:changefreq', ns)
            priority = url_entry.find('sm:priority', ns)
            
            assert loc is not None and loc.text, f"URL entry missing <loc>"
            assert lastmod is not None and lastmod.text, f"URL entry for {loc.text} missing <lastmod>"
            assert changefreq is not None and changefreq.text, f"URL entry for {loc.text} missing <changefreq>"
            assert priority is not None and priority.text, f"URL entry for {loc.text} missing <priority>"


class TestRobotsTxt:
    """Test GET /api/robots.txt endpoint"""
    
    def test_robots_returns_plaintext(self):
        """Robots.txt should return plain text"""
        response = requests.get(f"{BASE_URL}/api/robots.txt")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert 'text/plain' in response.headers.get('Content-Type', ''), "Content-Type should be text/plain"
    
    def test_robots_allows_public_pages(self):
        """Robots.txt should allow crawling of public pages"""
        response = requests.get(f"{BASE_URL}/api/robots.txt")
        assert response.status_code == 200
        
        content = response.text
        
        # Check for allowed pages
        allowed_pages = ['/shop', '/coa', '/about', '/contact', '/rewards', '/terms', '/privacy']
        for page in allowed_pages:
            assert f"Allow: {page}" in content, f"robots.txt should allow {page}"
    
    def test_robots_disallows_private_pages(self):
        """Robots.txt should disallow admin, partners, and API paths"""
        response = requests.get(f"{BASE_URL}/api/robots.txt")
        assert response.status_code == 200
        
        content = response.text
        
        # Check for disallowed pages
        disallowed_pages = ['/admin', '/partners', '/api/']
        for page in disallowed_pages:
            assert f"Disallow: {page}" in content, f"robots.txt should disallow {page}"
    
    def test_robots_includes_sitemap_url(self):
        """Robots.txt should include sitemap URL with correct domain"""
        response = requests.get(f"{BASE_URL}/api/robots.txt")
        assert response.status_code == 200
        
        content = response.text
        assert "Sitemap: https://redpep.shop/api/sitemap.xml" in content, "robots.txt should include sitemap URL"
    
    def test_robots_has_user_agent(self):
        """Robots.txt should specify User-agent directive"""
        response = requests.get(f"{BASE_URL}/api/robots.txt")
        assert response.status_code == 200
        
        content = response.text
        assert "User-agent:" in content, "robots.txt should have User-agent directive"


class TestSEOEndpointsIntegration:
    """Integration tests for SEO endpoints working together"""
    
    def test_sitemap_and_robots_use_same_domain(self):
        """Both sitemap and robots.txt should reference the same domain"""
        sitemap_resp = requests.get(f"{BASE_URL}/api/sitemap.xml")
        robots_resp = requests.get(f"{BASE_URL}/api/robots.txt")
        
        assert sitemap_resp.status_code == 200
        assert robots_resp.status_code == 200
        
        # Both should use redpep.shop
        assert 'https://redpep.shop' in sitemap_resp.text
        assert 'https://redpep.shop' in robots_resp.text
    
    def test_sitemap_priority_values_are_valid(self):
        """Priority values should be between 0.0 and 1.0"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200
        
        root = ET.fromstring(response.text)
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        priorities = root.findall('.//sm:priority', ns)
        
        for p in priorities:
            val = float(p.text)
            assert 0.0 <= val <= 1.0, f"Priority {val} should be between 0.0 and 1.0"
    
    def test_homepage_has_highest_priority(self):
        """Homepage should have priority 1.0"""
        response = requests.get(f"{BASE_URL}/api/sitemap.xml")
        assert response.status_code == 200
        
        # Check that homepage has priority 1.0
        assert '<loc>https://redpep.shop/</loc>' in response.text
        # Find the homepage entry and verify priority
        root = ET.fromstring(response.text)
        ns = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        
        for url_entry in root.findall('.//sm:url', ns):
            loc = url_entry.find('sm:loc', ns)
            if loc is not None and loc.text == 'https://redpep.shop/':
                priority = url_entry.find('sm:priority', ns)
                assert priority is not None and priority.text == '1.0', "Homepage should have priority 1.0"
                break
