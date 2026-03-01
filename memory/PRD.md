# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com.

## Tech Stack
- **Frontend**: React + Shadcn UI + TailwindCSS
- **Backend**: FastAPI (Python)
- **Database**: MongoDB
- **Checkout**: WooCommerce (live integration)
- **Email**: SMTP (Hostinger)
- **Domain**: https://redpep.shop

## Completed Features
- [x] Full product catalog, WooCommerce checkout, comprehensive admin panel
- [x] Customer auth, product reviews (star ratings, profanity filter, verified buyer badge)
- [x] Product-specific reviews with per-product average ratings
- [x] Multi-tiered loyalty, Price Match, social referral contest
- [x] Partner/Affiliate program (compensation types, promo discount, tips, payment history)
- [x] SEO: Dynamic meta tags, OG/Twitter, JSON-LD schemas, Sitemap, Robots.txt, canonical URLs
- [x] Google Search Console verification + Admin SEO Dashboard (editable keywords)
- [x] Per-variant stock control (Individual/Bulk/Both OOS)
- [x] Fiery hover effect on product cards
- [x] **Refund System**: 3-step modal (partial/full → amount → confirm), WooCommerce API integration, running refund totals, refund history per order, payment status tracking

## Key Refund API Endpoints
- `POST /api/admin/orders/{orderId}/refund` — Issue refund (amount, type, reason)
- `GET /api/admin/refunds/stats` — Running totals (count + amount)

## Upcoming Tasks
- [ ] **(P1) Blog/Research Section**: SEO content strategy
- [ ] **(P1) Batch Number Lookup Tool**: Product authenticity
- [ ] **(P2) Centralize Product Data**: Single API source of truth

## Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / Partner123 (promo: TESTFLU)
- **Test Customer**: verified_test@test.com / Test1234!
- **WC API**: ck_71f1902f...b9 / cs_a22df4f...67
