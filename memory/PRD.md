# Red Pepper Labs - Product Requirements Document

## CRITICAL: Post-Fork Data Migration
**EVERY TIME this project is forked, the agent MUST pull live data from redpep.shop before doing anything else.** The live site has the real data (partners, pricing, stock, subscribers, visitors, etc.) that may not be in the forked database. Run this migration:
```python
# Login to live: POST https://redpep.shop/api/admin/login
# Pull: GET /api/admin/partners, /api/admin/promo-codes, /api/pricing, /api/stock, 
#        /api/admin/subscribers, /api/admin/visitor-ips, /api/admin/visitors
# Import into DB (DB_NAME from backend/.env) and re-export seed_data.json
```
The seed_data.json in the backend directory is the persistence mechanism. It stores ALL critical data and restores it on fresh deployments. Visitor logs must NEVER be reset — they are a permanent counter.

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce with admin panel, partner/affiliate program, loyalty system, and advanced analytics.

## Core Architecture
- **Frontend**: React (port 3000) with Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI (port 8001) with MongoDB (DB: test_database from .env)
- **Domain**: redpep.shop
- **Third-party**: WooCommerce (checkout/payments), SMTP (Hostinger), ip-api.com (geolocation)

## What's Been Implemented

### Admin Dashboard (/admin)
- **Live Visitor Feed** panel showing IP addresses with geolocation and daily logs in a scrollable format
- New visitor flash animation (red highlight that fades over 3 seconds)
- Tabs: IP Addresses view and Daily Log view
- Auto-refresh every 30 seconds
- Red visitor stat labels (today, week, month, total) in top bar
- **Google Clicks Tracker** — tracks utm_source=google, daily/monthly stats
- Revenue breakdown, WooCommerce balance, partner broadcast banner
- Top products, order trends, status breakdown

### Data Persistence (seed_export.py)
**17 collections auto-exported to seed_data.json:**
- Partners (9), Promo codes (16), Product pricing (35), Product stock (31)
- Newsletter subscribers (13), Customers (with reward points)
- Partner commissions, Partner payouts
- Loyalty transactions, App settings
- Orders, Reviews, Custom products
- **Visitors** — NEVER reset, permanent counter
- **Visitor logs** (daily records) — NEVER reset
- **Google clicks** — NEVER reset
- **Partner clicks** — NEVER reset

### Partner Portal (/partners)
- Payment history with method and note display
- Commission tracking, click tracking, buyer list
- Broadcast banner, geo stats

### Customer Features
- Account with **Lifetime Points Earned** display
- Loyalty tier system, order history, reviews
- Admin Loyalty page shows **Lifetime** column
- Admin Customer Analytics shows **Lifetime Pts** column

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner (test)**: testinfluencer

## Prioritized Backlog

### P1
- Centralize Product Data — replace static productData.js with GET /api/products
- Batch Number Lookup Tool — customer-facing product authenticity verification

### P2
- Blog/Research section (deferred indefinitely)
