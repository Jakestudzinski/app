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
  ├── components/              - Shared UI (Header, ProductCard, LaunchBanner, etc.)
  ├── pages/                   - All pages (Shop, Home, Admin, etc.)
  ├── data/                    - Product data, COA data, product images
  └── context/                 - Cart, Auth, Admin contexts
```

## What's Been Implemented

### Core Pages & Features
- Age verification, Home, Shop, COA, Track Order, About, Contact
- Customer accounts (register, login, profile, order history)
- Launch countdown banner (March 6, 2026 → auto-removes March 26, 2026)
- Fiery flame text animation on Shop "RESEARCH" heading

### E-commerce
- **Individual-only** purchases (no bulk ordering)
- Cart, checkout → WooCommerce payment integration
- Promo codes, dynamic pricing overrides (admin-controlled sales)
- Quick reorder button on Account page

### Admin Panel
- Dashboard with split analytics: Top Single Vials & Top Bulk Orders
- Order management, product inventory & pricing control
- Product display name editing, low-stock toggle
- Subscriber management, email blast, promo codes
- Review moderation, contact message management with IP ban & delete
- Abandoned cart tracking

### Loyalty & Referrals
- Multi-tiered loyalty points (Bronze → Platinum)
- 90-day referral contest; winner gets $200 in reward points
- Public leaderboard, share buttons, URL shortener

### Shop Badges
- NEW (blue, products < 30 days old)
- LOW STOCK (orange, pulsing)
- SALE (with percentage off)
- OUT OF STOCK overlay

### COA Page
- Client names masked: first letter + asterisks + last letter
- All COA image mappings corrected (8 swaps fixed)
- Epitalon 50mg removed (incorrect COA)

## Key DB Collections
- `customers`, `orders`, `contact_messages` (with ip_address), `banned_ips`
- `product_pricing` (displayName, onSale), `product_stock` (lowStock)
- `social_referral_claims`, `contest_winners` (pointsAwarded)
- `loyalty_transactions`, `promo_codes`, `newsletter_subscribers`
- `wc_settings` - WooCommerce credentials stored in DB

## Credentials
- **Admin**: admin / Peptiderichgang
- **WooCommerce**: Stored in DB + .env (checkout.redpep.shop)

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration (fixed shippingAddress key bug)
- [x] Admin panel with full CRUD
- [x] Loyalty points system + dynamic pricing
- [x] Social media referral contest + leaderboard
- [x] Contest prize: $200 in reward points
- [x] Admin IP ban + message delete
- [x] Split top products widget: Single Vials & Bulk
- [x] Updated product images (GLP-2, GLP-3, 5-Amino-1MQ)
- [x] Admin product display name editing
- [x] COA client name masking + image swaps fixed
- [x] Low-stock badge system + NEW badge
- [x] Quick reorder button on Account page
- [x] **Individual-only products** (removed bulk ordering)
- [x] **Payment fix** (shippingAddress key mismatch)
- [x] **COA corrections** (8 image swaps + Epitalon removed)
- [x] Launch countdown banner (March 6, 2026)

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers
- [ ] Centralize product data (single source of truth)
