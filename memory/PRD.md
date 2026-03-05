# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce with admin panel, partner/affiliate program, loyalty system, and advanced analytics.

## Core Architecture
- **Frontend**: React (port 3000) with Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI (port 8001) with MongoDB
- **Domain**: redpep.shop
- **Third-party**: WooCommerce (checkout/payments), SMTP (Hostinger), ipapi.co (geolocation)

## What's Been Implemented

### E-Commerce
- Full product catalog with pricing overrides (sale/floor prices)
- Cart system with promo codes, loyalty points redemption
- WooCommerce checkout integration with payment URL generation
- Order tracking, status management, refunds
- Out-of-stock handling with per-variant stock control

### Admin Panel (/admin)
- Dashboard with revenue breakdown, analytics, WooCommerce balance
- Order management (view, update status, tracking, refunds, notes, deletion)
- Customer analytics with CLV, tier distribution
- Visitor tracking with geolocation (ip-api.com), daily/IP breakdown
- **Google Clicks Tracker** - tracks and displays clicks from Google (utm_source=google)
- Partner management with payment logging
- Newsletter subscriber management, email blast
- Promo code CRUD with sales tracking
- Inventory management with projections
- Product CRUD, pricing overrides
- Review moderation (approve, pause, censor, delete)
- Loyalty program settings and adjustment
- Referral contest management
- SEO tools (sitemap, robots.txt)
- Partner broadcast banner management
- IP ban system

### Partner Portal (/partners)
- Partner login and dashboard
- Commission tracking (daily, pay period, monthly)
- Click and conversion tracking
- **Payment logging** - admin can log manual payments (amount, method, note)
- Payout history with method and note display
- Buyer list
- Payment method configuration (CashApp, PayPal, Zelle)
- Support email
- Broadcast banner display
- Visitor geo stats

### Data Persistence System
- **seed_export.py** auto-exports ALL critical data to seed_data.json:
  - Partners, promo codes, product pricing, product stock
  - Newsletter subscribers, customers (with reward points)
  - Partner commissions, partner payouts
  - Loyalty transactions, app settings
  - Orders, reviews, custom products
- Auto-imports on deployment if collections are empty
- Triggered on every admin change (pricing, stock, promos, orders, loyalty, etc.)

### Customer Features
- Account registration/login with JWT
- Loyalty points system with multi-tier rewards
- Order history and tracking
- Review submission (verified purchase flagging)
- Referral program
- Price match guarantee
- Newsletter subscription

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / test

## Prioritized Backlog

### P1
- Centralize Product Data - replace static productData.js with GET /api/products endpoint
- Batch Number Lookup Tool - customer-facing product authenticity verification

### P2
- Blog/Research section (deferred indefinitely)

## Key API Endpoints
- POST /api/admin/partners/{id}/log-payment - Log manual partner payment
- POST /api/track-google-click - Track Google click
- GET /api/admin/google-clicks - Get Google click stats
- GET /api/admin/visitors - Visitor analytics
- GET /api/admin/visitor-ips - IP details with geolocation
- POST /api/track-visit - Track visitor (with geo lookup)
- All CRUD endpoints for orders, products, promo codes, etc.
