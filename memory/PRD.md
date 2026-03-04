# Red Pepper Labs - PRD

## Original Problem Statement
Build a professional, trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full e-commerce platform with WooCommerce integration, admin panel, partner/affiliate program, customer loyalty system, and comprehensive SEO.

## Core Architecture
- **Frontend**: React (CRA) + Tailwind + Shadcn/UI + Framer Motion
- **Backend**: FastAPI + MongoDB (Motor async)
- **Payments**: WooCommerce REST API (checkout + refunds)
- **Email**: SMTP (Hostinger) for order confirmations, refund notifications, tracking, referral emails
- **Domain**: redpep.shop

## What's Been Implemented

### E-Commerce
- Product catalog with individual & bulk pricing
- WooCommerce checkout integration
- Per-variant inventory control (individual/bulk stock)
- Promo codes (percentage & fixed dollar)
- Loyalty points system with tiered rewards
- Order tracking & management

### Admin Panel (/admin)
- Dashboard with KPI cards, revenue breakdown, recent orders
- **WooCommerce Payments Overview** (Net Balance, Collected, Refunded, Pending) - NEW
- Orders management with status/payment updates
- Customer management & analytics
- Product management with pricing overrides (sale prices, floor prices)
- Per-variant inventory management
- Partner/affiliate management
- Promo code management
- Review moderation
- Referral tracking
- Loyalty settings configuration
- SEO dashboard (keywords, sitemap, robots.txt)
- Direct WooCommerce refund processing with **email notifications** - NEW
- Price match guarantee system (web scraping)
- Email blast tool
- Abandoned cart tracking

### Partner Portal (/partners)
- Partner login & dashboard
- **Individual referral URL** prominently displayed at top - NEW
- Commission tracking (daily/monthly/period)
- Click tracking
- Payment history
- Buyer analytics
- **Visible logout button with text** - NEW
- **Correct promo discount display ($15 fixed)** - NEW
- Social media marketing tips

### Customer-Facing
- Age verification gate (21+)
- Shop page with filtering, stock status, sale badges
- Product detail modals with reviews & ratings
- "Verified Purchase" badges on reviews
- **About page with Featured Compounds + sale prices** - NEW
- Rewards/loyalty page with tier progression
- Referral system
- Order lookup
- Contact form

### SEO
- Dynamic meta tags, Open Graph, canonical URLs
- JSON-LD schemas (Organization, Website, Breadcrumb, Product, ItemList)
- Sitemap.xml & robots.txt generation
- Google Search Console verification
- Admin SEO keyword management

### Technical Features
- **Partner commissions deferred to payment confirmation** (not order creation) - NEW
- **OOS products: Add to Cart disabled per variant stock** - NEW
- **Tier levels based on lifetime points** (don't drop on spending) - VERIFIED
- **Data seeding on startup** for persistence across deployments - NEW
- Webhook-based order completion: WC payment → status "completed" + paymentStatus "paid"

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / test123

## Key API Endpoints
- `POST /api/admin/login` - Admin auth
- `GET /api/admin/woocommerce/balance` - Payments overview
- `POST /api/admin/orders/{id}/refund` - Process refund + email
- `PATCH /api/admin/orders/{id}/status` - Update order/payment status (triggers commission if marking paid)
- `POST /api/webhooks/woocommerce` - WC webhook (sets completed + paid + commissions)
- `GET /api/partners/dashboard` - Partner data with URL, discount type
- `GET /api/pricing` - Product pricing overrides
- `GET /api/stock` - Per-variant stock status

## NOT Doing (per user request)
- Batch Number Lookup Tool
- Centralize Product Data (productData.js refactor)
- Additional refactoring

## Backlog
- Blog/research section (deferred by user)
