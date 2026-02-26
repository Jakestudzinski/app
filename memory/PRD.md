# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies. Must include 21+ age verification with terms agreement before entering. Uses WooCommerce for payment processing.

## What's Been Implemented

### Phase 1-6 (Previous Sessions)
- Full site: Home, Shop, COA, About, Contact, Terms with age verification
- 30 products with cart, checkout, newsletter, COAs
- Admin panel (dashboard, orders, subscribers, messages, email blast, promo codes, abandoned carts)
- SMTP email integration, order tracking, analytics

### Phase 7 - Customer Accounts & Referral System
- Customer JWT auth (register/login/profile/addresses/orders)
- WooCommerce referral system (automated, toggleable)
- Admin referral management

### Phase 8 - Reviews & Welcome Back
- Welcome back banner for logged-in customers
- Customer review system (submit from account, auto-scrolling carousel on homepage)
- Admin review management (pause/delete/global toggle)
- "Customers Rate Us: X.X/5" average badge

### Phase 9 - Product Images & Checkout (February 2026)
- All 30 products have dedicated individual photos
- Admin footer link added
- Seamless WooCommerce checkout via REST API at checkout.redpep.shop

### Phase 10 - Loyalty Points System & COA Fix (February 2026)
- COA Page: Added "Client" column showing pre-masked client names
- Loyalty Points System with backend, customer account, checkout redemption, admin management
- Configurable settings: points per dollar, redemption rate, minimum threshold

### Phase 11 - Tiered Loyalty & UI Cleanup (February 2026)
- **Removed "Research Only" badge** from all product cards and detail modal
- **Fiery flame animation** on "RESEARCH" word in "RESEARCH PEPTIDES" heading (CSS gradient animation with glow)
- **Tiered Loyalty Levels**: Bronze (0pts, 1x) -> Silver (500pts, 1.25x) -> Gold (2000pts, 1.5x) -> Platinum (5000pts, 2x)
  - Tiers based on lifetime points earned
  - Tier multiplier boosts points earned per order
  - Customer Account: Shows tier badge, progress bar to next tier, all tier cards
  - Admin Panel: Tier breakdown stats, configurable tier names/thresholds/multipliers/colors, tier column in customer table

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI, PyJWT, MongoDB, SMTP (Hostinger)
- WooCommerce: REST API at checkout.redpep.shop (Read/Write keys)

## API Endpoints
### Public
- POST /api/newsletter/subscribe | POST /api/contact | POST /api/orders
- GET /api/orders/{id} | POST /api/orders/lookup | POST /api/promo-codes/validate
- GET /api/referral-program/status | POST /api/webhooks/woocommerce
- GET /api/reviews | GET /api/stock

### Customer Auth
- POST /api/auth/register | POST /api/auth/login
- GET/PATCH /api/auth/me | GET /api/auth/orders | GET /api/auth/reviews
- POST /api/auth/addresses | DELETE /api/auth/addresses/{id}
- POST /api/reviews
- GET /api/auth/loyalty | POST /api/loyalty/redeem

### Admin
- Full CRUD for orders, subscribers, messages, email blasts, templates, promo codes
- Abandoned carts, referrals, reviews, inventory management
- GET/POST /api/admin/loyalty/settings | GET /api/admin/loyalty/customers | POST /api/admin/loyalty/adjust

## DB Collections
- **customers**: `{ email, passwordHash, firstName, lastName, loyaltyPoints, lifetimePoints, ... }`
- **orders**: `{ orderId, customer, items, loyaltyPointsUsed, loyaltyDiscount, total, status, ... }`
- **loyalty_transactions**: `{ id, email, type, points, orderId, note, createdAt }`
- **app_settings**: `{ key: "loyalty_config", config: { pointsPerDollar, redemptionRate, minRedemption, enabled, tiers: [...] } }`

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
