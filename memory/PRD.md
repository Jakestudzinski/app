# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce with admin panel, partner/affiliate program, loyalty system, and advanced analytics.

## Core Architecture
- **Frontend**: React (port 3000) with Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI (port 8001) with MongoDB (DB: test_database)
- **Domain**: redpep.shop
- **Third-party**: WooCommerce (checkout/payments), SMTP (Hostinger), ip-api.com (geolocation)

## What's Been Implemented

### E-Commerce
- Full product catalog with 35 pricing overrides (32 on sale)
- Cart system with promo codes, loyalty points redemption
- WooCommerce checkout integration
- Order tracking, status management, refunds
- Out-of-stock handling with per-variant stock control (31 stock records)

### Admin Panel (/admin)
- Dashboard with revenue, analytics, WooCommerce balance
- Order management (view, update, tracking, refunds, delete)
- Customer analytics with CLV, tier distribution, **lifetime points column**
- Visitor tracking with geolocation — **93 unique visitors, 611 total hits persisted**
- **Google Clicks Tracker** — tracks utm_source=google, shows daily/monthly stats
- Partner management with **payment logging** (amount, method, note, period)
- 9 active partners (Karen, Prettipeppa, jinglebarbells, nicholeb, nikki, Thepinkproblem, Test, Gabbi, Test Influencer)
- Newsletter subscriber management (13 subscribers), email blast
- 16 promo codes with sales tracking
- Inventory management
- Product CRUD, pricing overrides
- Review moderation
- Loyalty program with **lifetime points** column in tables
- Referral contest, SEO tools, IP ban system
- Partner broadcast banner management
- **Red visitor stat labels** (today, week, month, total)

### Partner Portal (/partners)
- Login, dashboard, commission tracking
- Click and conversion tracking
- **Payment history** with method and note display
- Buyer list, payment config, support
- Broadcast banner display, visitor geo stats

### Customer Portal
- Account with loyalty tab showing **Lifetime Points Earned** box
- Tier progress bar with lifetime points tracking
- Order history, reviews, referrals

### Data Persistence System (seed_export.py)
**ALL critical data auto-exports to seed_data.json on any admin change:**
- Partners (9), Promo codes (16), Product pricing (35), Product stock (31)
- Newsletter subscribers (13), Customers (33 with reward points)
- Partner commissions, Partner payouts (9)
- Loyalty transactions (28), App settings (5)
- Orders, Reviews (21), Custom products
- **Visitors (92)** — NEVER reset, permanent counter
- **Visitor logs (106 daily records, 611 hits)** — NEVER reset
- **Google clicks** — NEVER reset
- **Partner clicks (5)** — NEVER reset

Auto-imports on fresh deployment if collections are empty.

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner (test)**: testinfluencer

## Prioritized Backlog

### P1
- Centralize Product Data — replace static productData.js with GET /api/products
- Batch Number Lookup Tool — customer-facing product authenticity verification

### P2
- Blog/Research section (deferred indefinitely)
