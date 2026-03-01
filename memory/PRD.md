# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com.

## Tech Stack
- **Frontend**: React + Shadcn UI + TailwindCSS
- **Backend**: FastAPI (Python)
- **Database**: MongoDB
- **Checkout**: WooCommerce
- **Email**: SMTP (Hostinger)
- **Domain**: https://redpep.shop

## Completed Features
- [x] Full product catalog, WooCommerce checkout, comprehensive admin panel
- [x] Customer auth, product reviews (star ratings, profanity filter, verified buyer badge)
- [x] Product-specific reviews with per-product average ratings
- [x] Multi-tiered loyalty, Price Match, social referral contest
- [x] Partner/Affiliate program (compensation types, promo discount, tips, payment history)
- [x] **SEO Optimization**: Dynamic meta tags, OG/Twitter cards, JSON-LD schemas (Organization, WebSite, BreadcrumbList, Product+AggregateRating, ItemList), Sitemap.xml, Robots.txt, canonical URLs
- [x] **Google Search Console**: Verification meta tag + DNS TXT record instructions
- [x] **Admin SEO Dashboard**: KPIs, indexed pages, schemas, rich snippets, editable target keywords (DB-stored)
- [x] **Per-variant stock control**: Individual/Bulk/Both OOS toggles; in-stock variant remains purchasable; auto-selects available variant in product modal
- [x] **Header**: Home link removed, About is first nav item
- [x] **Fiery hover effect**: CSS flame/smoke/ember particle animations on product card hover
- [x] Newsletter, contact form, visitor tracking, scroll-to-top
- [x] Backend refactored into modular routers

## Key API Endpoints
- `GET /api/admin/stock` — Returns stock + variantStock (individualInStock, bulkInStock)
- `POST /api/admin/stock/{id}` — Toggle stock with per-variant fields
- `GET /api/admin/seo` — SEO dashboard data (editable keywords from DB)
- `PUT /api/admin/seo/keywords` — Update SEO target keywords
- `GET /api/sitemap.xml` / `GET /api/robots.txt` — Crawler endpoints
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
