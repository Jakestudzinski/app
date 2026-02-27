# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce and marketing site with admin panel, loyalty system, referral contests, and dynamic pricing.

## Tech Stack
- **Frontend**: React, Tailwind CSS, Shadcn UI, React Router, Framer Motion
- **Backend**: FastAPI (Python), PyJWT, Motor (async MongoDB)
- **Database**: MongoDB
- **Integrations**: WooCommerce (checkout), SMTP/Hostinger (emails)

## Architecture
```
/app/backend/server.py         - Monolithic FastAPI (all endpoints)
/app/backend/customer_auth.py  - Customer auth logic
/app/backend/services/email_service.py  - SMTP email
/app/backend/woocommerce_service.py - WooCommerce integration
/app/frontend/src/
  ├── components/              - Shared UI (Header, ProductCard, ReferralLeaderboard)
  ├── pages/                   - All pages (Shop, Home, Admin, etc.)
  ├── data/                    - Product data, COA data, product images
  └── context/                 - Cart, Auth, Admin contexts
```

## What's Been Implemented

### Core Pages & Features
- Age verification gate, Home, Shop, COA, Track Order, About, Contact pages
- Customer accounts (register, login, profile, order history)
- Fiery flame text animation on Shop page "RESEARCH" heading

### E-commerce
- Cart system with single vial + bulk ordering
- Checkout flow -> WooCommerce payment integration
- Promo codes, dynamic pricing overrides (admin-controlled sales)
- **Quick reorder** button on Account page (adds past order items to cart)

### Admin Panel
- Dashboard with split analytics: **Top Single Vials** & **Top Bulk Orders**
- Order management, product inventory & pricing control
- **Product display name editing** from Inventory tab
- **Low-stock toggle** per product (shows "LOW STOCK" badge on shop)
- Subscriber management, email blast tool, promo code management
- Review moderation, contact message management
- **IP ban** and **message delete** functionality
- Abandoned cart tracking

### Loyalty & Referrals
- Multi-tiered loyalty points (Bronze -> Platinum)
- 90-day social media referral contest; winner gets **$200 in reward points**
- Public leaderboard, share buttons, URL shortener

### Shop Badges
- **NEW** badge (blue) on products added within last 30 days
- **LOW STOCK** badge (orange, pulsing) when admin marks product
- **SALE** badge with percentage off
- **OUT OF STOCK** overlay
- **BULK ONLY** indicator

### COA Page
- Client names masked: first letter + asterisks + last letter (e.g., `J****n`)

## Key DB Collections
- `customers`, `orders`, `contact_messages` (with ip_address), `banned_ips`
- `product_pricing` (with displayName, onSale fields), `product_stock` (with lowStock)
- `social_referral_claims`, `contest_winners` (with pointsAwarded)
- `loyalty_transactions`, `promo_codes`, `newsletter_subscribers`

## Credentials
- **Admin**: admin / Peptiderichgang

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration
- [x] Admin panel with full CRUD
- [x] Loyalty points system + dynamic pricing
- [x] Social media referral contest + leaderboard
- [x] Contest prize: $200 in reward points
- [x] Admin IP ban + message delete
- [x] Split top products widget: Single Vials & Bulk
- [x] Updated product images (GLP-2 20mg, GLP-3 10mg, 5-Amino-1MQ)
- [x] Admin product display name editing
- [x] COA client name masking
- [x] Low-stock badge system
- [x] Quick reorder button on Account page
- [x] NEW badge for recently added products

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers
- [ ] Centralize product data (single source of truth)
