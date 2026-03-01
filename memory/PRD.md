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
  server.py, database.py, models.py, auth.py, helpers.py
  customer_auth.py, email_service.py, woocommerce_service.py, referral_service.py
  routers/
    public.py            # Public endpoints + product ratings + sitemap.xml + robots.txt
    orders.py, customers.py (reviews w/ verified purchase), admin.py (SEO endpoint), partners.py, price_match.py

/app/frontend/src/
  components/
    SEOHead.jsx          # All SEO: meta tags, OG, Twitter, JSON-LD schemas (DOM-based)
    ProductImage.jsx, ProductCard.jsx, ProductDetailModal.jsx
    ReviewsCarousel.jsx, ScrollToTop.jsx
  pages/
    HomePage, ShopPage, COAPage, AboutPage, ContactPage, RewardsPage
    AuthPage, AccountPage, CartPage, CheckoutPage, TermsPage, PrivacyPage
    OrderTrackingPage, PartnerPage
    admin/ (AdminLayout, AdminDashboard, AdminSEOPage + all others)
```

## Completed Features
- [x] Full product catalog, WooCommerce checkout, comprehensive admin panel
- [x] Customer auth, product reviews (star ratings + profanity filter + verified buyer badge)
- [x] Product-specific reviews with per-product average ratings
- [x] Multi-tiered loyalty, Price Match, social referral contest
- [x] Partner/Affiliate program (compensation types, promo discount, tips, payment history)
- [x] **SEO Optimization (redpep.shop)**:
  - Dynamic meta tags per page (title, description, keywords, OG, Twitter)
  - JSON-LD: Organization, WebSite+SearchAction, BreadcrumbList, Product+AggregateRating, ItemList
  - Sitemap.xml (10 pages) + Robots.txt
  - Canonical URLs on all 13 pages
  - Google Search Console verification: `DBE7OF8QnS_ublRFWHPs3C1siM2qM69YDNvuDfY5Tyo`
  - **Admin SEO Dashboard**: KPIs, indexed pages, schemas, rich snippet eligibility, keywords

## Key API Endpoints
- `GET /api/sitemap.xml` — XML sitemap
- `GET /api/robots.txt` — Crawler directives
- `GET /api/admin/seo` — SEO dashboard data (admin auth required)
- `GET /api/reviews/ratings` — Bulk per-product ratings
- `POST /api/reviews` — Submit review (auto verified purchase check)

## Upcoming Tasks
- [ ] **(P1) Blog/Research Section**: SEO content strategy
- [ ] **(P1) Batch Number Lookup Tool**: Product authenticity
- [ ] **(P2) Centralize Product Data**: Single API source of truth

## Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / Partner123 (promo: TESTFLU)
- **Test Customer**: verified_test@test.com / Test1234!
