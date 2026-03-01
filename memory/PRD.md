# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce and marketing site with admin panel, loyalty system, referral contest, partner/affiliate program, and more.

## Tech Stack
- **Frontend**: React + Shadcn UI + TailwindCSS
- **Backend**: FastAPI (Python)
- **Database**: MongoDB
- **Checkout**: WooCommerce (live integration)
- **Email**: SMTP (Hostinger)
- **Web Scraping**: BeautifulSoup4
- **Domain**: https://redpep.shop

## Code Architecture
```
/app/backend/
  server.py              # Slim entry point
  database.py, models.py, auth.py, helpers.py
  customer_auth.py, email_service.py, woocommerce_service.py, referral_service.py
  routers/
    public.py            # Public endpoints + product ratings + sitemap.xml + robots.txt
    orders.py, customers.py, admin.py, partners.py, price_match.py

/app/frontend/src/
  components/
    SEOHead.jsx          # All SEO: meta tags, OG, Twitter, JSON-LD schemas
    ProductImage.jsx, ProductCard.jsx, ProductDetailModal.jsx
    ReviewsCarousel.jsx, ScrollToTop.jsx, Header.jsx, Footer.jsx
  pages/
    HomePage.jsx, ShopPage.jsx, COAPage.jsx, AboutPage.jsx
    ContactPage.jsx, RewardsPage.jsx, AuthPage.jsx, AccountPage.jsx
    CartPage.jsx, CheckoutPage.jsx, TermsPage.jsx, PrivacyPage.jsx
    OrderTrackingPage.jsx, PartnerPage.jsx
    admin/ (AdminLayout, AdminDashboard, etc.)
  data/
    products.js, productImages.js
```

## Completed Features
- [x] Full product catalog, WooCommerce checkout, admin panel
- [x] Customer Analytics Dashboard, promo code editing
- [x] Customer auth, product reviews (star ratings + profanity filter + verified buyer badge)
- [x] Product-specific reviews with per-product average ratings on cards and modals
- [x] Multi-tiered loyalty program, Price Match Guarantee, social referral contest
- [x] Partner/Affiliate program (compensation options, promo discount, influencer tips, payment history)
- [x] **SEO Optimization (redpep.shop)**:
  - Dynamic meta tags per page (title, description, keywords)
  - Open Graph and Twitter Card tags for social sharing
  - JSON-LD structured data: Organization, WebSite, BreadcrumbList, Product (with AggregateRating), ItemList
  - Sitemap.xml (10 public pages, proper priorities and changefreq)
  - Robots.txt (allows public, blocks admin/partners/api)
  - Canonical URLs on all 13 pages
  - Keywords: peptides, peppers, ghk, bpc, reta, retatrutide, glp, biohacking + product-specific
- [x] Newsletter, contact form, visitor tracking, scroll-to-top
- [x] Backend refactored into modular routers

## Key SEO Endpoints
- `GET /api/sitemap.xml` — XML sitemap for all public pages
- `GET /api/robots.txt` — Crawler directives

## Upcoming Tasks
- [ ] **(P1) Blog/Research Section**: SEO content strategy
- [ ] **(P1) Batch Number Lookup Tool**: Product authenticity
- [ ] **(P2) Centralize Product Data**: Single API source of truth

## Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / Partner123 (promo: TESTFLU)
- **Test Customer**: verified_test@test.com / Test1234!
