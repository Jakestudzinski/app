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
/app/backend/email_service.py  - SMTP email
/app/backend/woocommerce_service.py - WooCommerce integration
/app/frontend/src/
  ├── components/              - Shared UI (Header, ProductCard, ReferralLeaderboard)
  ├── pages/                   - All pages (Shop, Home, Admin, etc.)
  ├── data/                    - Product data, COA data, product images
  └── context/                 - Cart, Auth, Admin contexts
```

## What's Been Implemented

### Core Pages & Features
- Age verification gate
- Home page with hero, reviews carousel, referral leaderboard
- Shop page with product catalog, sale pricing, bulk ordering
- Product detail modals with dynamic pricing
- COA (Certificate of Analysis) page with masked client names
- Track Order page
- About page
- Contact page
- Customer accounts (register, login, profile, order history)

### E-commerce
- Cart system with single vial + bulk ordering
- Checkout flow → WooCommerce payment integration
- Promo codes system
- Dynamic pricing overrides (admin-controlled sales)

### Admin Panel
- Dashboard with stats, split product analytics (Single Vials & Bulk), order trends
- Order management (status updates, tracking, notes)
- Product inventory & pricing control
- Subscriber management
- Email blast tool with templates
- Promo code management
- Review moderation
- Contact message management with **delete messages** and **IP ban** functionality
- Abandoned cart tracking

### Loyalty & Referrals
- Multi-tiered loyalty points system (Bronze → Platinum)
- Earn/redeem points, tier multipliers
- 90-day social media referral contest
- Winner gets **$200 in reward points** (added directly to their account)
- Public leaderboard widget on homepage
- Share on X/Twitter and TikTok buttons
- URL shortener (/r/:code) for referral links
- IP-based claim limits, admin approval workflows
- Email notifications for claims and winners

### Admin Tools
- IP banning from contact messages (spam control)
- Message deletion
- Banned IPs management panel

## Key DB Collections
- `customers` - User accounts with loyalty points
- `orders` - Order records with items (including isBulk flag)
- `contact_messages` - Contact form submissions (with ip_address)
- `banned_ips` - Banned IP addresses
- `pricing_overrides` / `product_pricing` - Dynamic pricing
- `social_referral_claims` - Referral contest entries
- `contest_winners` - Contest winner records (with pointsAwarded)
- `loyalty_transactions` - Points earn/redeem history
- `promo_codes` - Discount codes
- `newsletter_subscribers` - Email list

## Credentials
- **Admin**: admin / Peptiderichgang

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration
- [x] Admin panel with full CRUD
- [x] Loyalty points system
- [x] Dynamic pricing with sale badges
- [x] Social media referral contest
- [x] Public leaderboard + share buttons
- [x] URL shortener for referral links
- [x] Contest prize: $200 in reward points (was store credit)
- [x] Admin IP ban + message delete for contact messages
- [x] Split top products widget: Single Vials & Bulk
- [x] Updated product images for GLP-2 20mg and GLP-3 10mg

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers
- [ ] Centralize product data (single source of truth)
