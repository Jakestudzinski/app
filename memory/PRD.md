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

## Code Architecture (Post-Refactoring)
```
/app/backend/
  server.py              # Slim entry point (~55 lines)
  database.py            # MongoDB client and db reference
  models.py              # All Pydantic request models
  auth.py                # Admin, customer, partner token helpers
  helpers.py             # Shared helpers (loyalty, contest, pay period)
  customer_auth.py       # Customer auth service
  email_service.py       # Email sending functions
  woocommerce_service.py # WooCommerce integration
  referral_service.py    # Referral program logic
  routers/
    public.py            # Public endpoints + product ratings bulk API
    orders.py            # Order CRUD, promo validation, WC webhook
    customers.py         # Customer auth, reviews (with profanity filter + verified purchase), loyalty
    admin.py             # Admin panel endpoints + Customer Analytics + Review censor
    partners.py          # Partner auth, dashboard, compensation types, admin CRUD
    price_match.py       # Price match system
```

## Completed Features
- [x] Full product catalog with pricing, stock management
- [x] WooCommerce checkout with server-side price enforcement
- [x] Admin panel (dashboard, orders, inventory, products, promos, email blasts, templates, subscribers, messages, banned IPs, reviews with censor, loyalty, referrals, visitors)
- [x] **Customer Analytics Dashboard** — KPIs (CLV, AOV, repeat rate), tier distribution, top customers
- [x] **Promo code editing** — Admin can edit discount %, type, min order, max uses
- [x] Customer auth (register, login, profile, orders, addresses, reviews, loyalty, referral codes)
- [x] **Product reviews with star ratings and profanity filter** — Per-product 1-5 star ratings, vulgar language rejection, admin censor/hide/delete
- [x] **Product-specific reviews** — Reviews tied to individual products via product selector dropdown, per-product average ratings on product cards, reviews section in product detail modal
- [x] **Verified Buyer badge** — Cross-references reviewer's order history with the reviewed product; shows "Verified Buyer" badge on reviews in product modal, homepage carousel, and account page
- [x] Multi-tiered loyalty program with dynamic per-tier dollar breakdowns on Rewards page
- [x] Price Match Guarantee (auto + manual, URL security scanning, floor prices)
- [x] Social referral contest (90-day cycles, leaderboard)
- [x] Partner/Affiliate program:
  - Promo discount % text display (copy button removed)
  - Pay period dates, deposit history
  - **Compensation options**: Revenue share OR reward points per period
  - **Promo discount %**: Set when creating partner
  - Social Media Influencer Tips section
  - Admin: clicks & conversion % per pay period
  - **Admin Edit Partner**: Full edit form matching Add Partner (compensation_type, promo_discount, reward_points)
- [x] **Shop page**: Inline filter buttons (Both/Individual/Bulk), individual first, no view toggle, per-product star ratings
- [x] **Scroll to top** on every page navigation site-wide
- [x] **Sign out redirects** — Admin and partner logout → homepage
- [x] **Product images**: Grid-based sprite cropping system + individual dedicated photos, images fill containers
- [x] **Admin sidebar**: Clean layout without "Back to Site" link
- [x] Newsletter, contact form, abandoned cart recovery, visitor tracking
- [x] Backend refactored into modular router files

## Key API Endpoints (Reviews)
- `GET /api/reviews` — All approved reviews (site-wide)
- `GET /api/reviews/ratings` — Bulk per-product average ratings for product cards
- `GET /api/reviews/product/{product_id}` — Reviews for a specific product
- `POST /api/reviews` — Submit review (requires customer auth, productId, productName, rating, text; auto-checks verified purchase)

## Upcoming Tasks
- [ ] **(P1) Blog/Research Section**: SEO and engagement
- [ ] **(P1) Batch Number Lookup Tool**: Product authenticity
- [ ] **(P2) Centralize Product Data**: Single API source of truth

## Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / Partner123 (promo: TESTFLU)
- **Test Customer (verified buyer)**: verified_test@test.com / Test1234!
