# Red Pepper Labs - PRD

## Original Problem Statement
Build a professional, trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com.

## Core Architecture
- **Frontend**: React (CRA) + Tailwind + Shadcn/UI + Framer Motion
- **Backend**: FastAPI + MongoDB (Motor async)
- **Payments**: WooCommerce REST API (checkout + refunds)
- **Email**: SMTP (Hostinger)
- **Domain**: redpep.shop

## What's Been Implemented

### E-Commerce
- Product catalog (individual/bulk), WooCommerce checkout, per-variant inventory
- Promo codes (% & fixed $), loyalty points (lifetime-based tiers), order tracking
- Partner commissions deferred to payment confirmation only

### Admin Panel (/admin)
- Dashboard: KPIs, WooCommerce Payments Overview, Revenue Breakdown
- **Partner Broadcast Banner**: Admin can set message, type (info/warning/success/promo), toggle on/off — displays on all partner portals
- Orders, customers, products, pricing, inventory, partners, promo codes
- Review moderation, referral tracking, loyalty settings, SEO dashboard
- WooCommerce refund processing + email notifications
- Price match, email blast, abandoned cart tracking

### Partner Portal (/partners)
- **Broadcast banner** from admin displayed at top (dismissable)
- Individual referral URL, commission tracking (paid orders only)
- $15 fixed promo discount, visible logout button
- Social media tips (@pepelabs)

### Customer-Facing
- Age verification, Shop + LaunchBanner + fire sale text
- Product details, reviews (verified purchase badges), OOS cart disabled
- About page with Featured Compounds + sale prices
- Referral: sign in → URL → 90-day contest ($200 reward points)
- COA page: vendor COAs (no download), vendor notice
- Shipping tooltip (Processing 1-2 days, Delivery 3-5 days, Total 4-7 days)
- "Please allow up to 2 days for processing" on all cart views

### Social Media
- Twitter/X (@redpeplabs) + TikTok (@pepelabs) icons in header

### Data Persistence
- Startup seed script preserves partners, promo codes, loyalty config across redeployments
- Partner: testinfluencer / test123 / code TESTFLU / $15 fixed discount / 20% commission

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / test123

## Key API Endpoints
- `GET/POST /api/admin/partner-banner` - Manage partner broadcast banner
- `GET /api/partner-banner` - Public endpoint for partner banner
- `GET /api/admin/woocommerce/balance` - Payments overview
- `POST /api/admin/orders/{id}/refund` - Process refund + email

## NOT Doing (per user)
- Batch Number Lookup Tool, Centralize Product Data, Blog/research section
