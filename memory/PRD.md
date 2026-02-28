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
  server.py              # Slim entry point (~55 lines) - FastAPI app, CORS, router includes
  database.py            # MongoDB client and db reference
  models.py              # All Pydantic request models
  auth.py                # Admin, customer, partner token helpers
  helpers.py             # Shared helpers (loyalty, contest, pay period)
  customer_auth.py       # Customer auth service
  email_service.py       # Email sending functions
  woocommerce_service.py # WooCommerce integration
  referral_service.py    # Referral program logic
  routers/
    __init__.py
    public.py            # Public endpoints (root, stock, pricing, newsletter, contact, reviews, tiers, leaderboard)
    orders.py            # Order CRUD, promo validation, WC webhook, abandoned carts
    customers.py         # Customer auth, reviews, loyalty, referral claims
    admin.py             # All admin panel endpoints + Customer Analytics
    partners.py          # Partner auth, dashboard, admin partner CRUD with pay period data
    price_match.py       # Price match check, manual request, URL scanner, admin queue
```

## Completed Features
- [x] Full product catalog with pricing, stock management
- [x] WooCommerce checkout integration with server-side price enforcement
- [x] Admin panel (dashboard, orders, inventory, products, promos, email blasts, templates, subscribers, messages, banned IPs, reviews, loyalty, referrals, visitors, WC config)
- [x] **Customer Analytics Dashboard** — KPIs (CLV, AOV, repeat rate), tier distribution, top customers by revenue, new customer trends
- [x] Customer auth (register, login, profile, orders, addresses, reviews, loyalty, referral codes)
- [x] Multi-tiered loyalty rewards program (Bronze/Silver/Gold/Platinum)
- [x] Dynamic Rewards page with **per-tier dollar breakdowns** ($1.00-$2.00 back per $100 by tier)
- [x] Price Match Guarantee (auto + manual, URL security scanning, floor prices)
- [x] Social referral contest system (90-day cycles, leaderboard)
- [x] Partner/Affiliate program with:
  - **Copy promo code button**
  - **Pay period schedule** (1st-15th & 16th-End of Month)
  - **Deposit/payout history** in payment tab
  - Admin view with **clicks & conversion % per pay period**
- [x] Newsletter signup with IP outlier detection
- [x] Contact form with IP banning
- [x] Abandoned cart recovery with email reminders
- [x] Visitor tracking and analytics
- [x] **Backend refactoring** (Feb 2026): Monolithic server.py split into 10 modular files

## Key DB Collections
- users, customers, orders, products, product_stock, product_pricing, custom_products
- newsletter_subscribers, contact_messages, banned_ips
- promo_codes, abandoned_carts, reviews, email_blasts, email_templates
- loyalty_transactions, referrals, referral_logs, social_referral_claims, contest_winners
- price_match_log, price_match_requests, price_match_floors, customer_price_matches
- partners, partner_commissions, partner_clicks, partner_payouts
- visitor_logs, app_settings

## Upcoming Tasks
- [ ] **(P1) Blog/Research Section**: New section for SEO and engagement
- [ ] **(P1) Batch Number Lookup Tool**: Product authenticity/quality lookup
- [ ] **(P2) Centralize Product Data**: Merge static productData.js and DB products

## Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / Partner123 (promo: TESTFLU)

## 3rd Party Integrations
- WooCommerce (live checkout)
- SMTP Hostinger (emails)
- BeautifulSoup4 (web scraping)
