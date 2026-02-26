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
- **All 30 products** now have dedicated individual photos (uploaded by user)
- **Admin footer link** added at bottom of every page
- **Seamless WooCommerce checkout**: Orders created via WC REST API at checkout.redpep.shop
  - Customer auto-redirected to direct WC payment page after placing order
  - No more generic store redirect — goes straight to order payment form
  - Graceful fallback if WC API unavailable

### Phase 10 - Loyalty Points System & COA Fix (February 2026)
- **COA Page Bug Fix**: Added "Client" column to COA table showing pre-masked client names to protect privacy
- **Loyalty Points System** (full implementation):
  - **Backend**: Award points on order, fetch balance/history, redeem points at checkout
  - **Customer Account**: New "Loyalty" tab showing balance, dollar value, how-it-works, transaction history
  - **Checkout Integration**: Logged-in customers can redeem loyalty points for discounts at checkout
  - **Admin Panel**: New /admin/loyalty page with program settings, stats, customer points table, manual point adjustment
  - Configurable: points per dollar, redemption rate, minimum threshold, enable/disable toggle

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI, PyJWT, MongoDB, SMTP (Hostinger)
- WooCommerce: REST API at checkout.redpep.shop (Read/Write keys)
- Background Jobs: apscheduler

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
- Abandoned carts, referrals, reviews management
- GET/POST /api/admin/loyalty/settings | GET /api/admin/loyalty/customers | POST /api/admin/loyalty/adjust
- GET/PATCH/DELETE /api/admin/reviews | POST /api/admin/reviews/toggle-display
- GET/POST /api/admin/stock/{product_id}

## DB Collections
- **customers**: `{ email, passwordHash, firstName, lastName, phone, addresses, loyaltyPoints, createdAt }`
- **orders**: `{ orderId, customer, items, subtotal, discount, loyaltyPointsUsed, loyaltyDiscount, total, status, paymentStatus, ... }`
- **loyalty_transactions**: `{ id, email, type: "earn"|"redeem"|"adjust", points, orderId, note, createdAt }`
- **app_settings**: `{ key: "loyalty_config", config: { pointsPerDollar, redemptionRate, minRedemption, enabled } }`
- **reviews**: `{ customer_id, rating, text, status, created_at }`
- **promo_codes**: `{ code, discountType, discountValue, isActive }`
- **referrals**: `{ referrer_id, referred_customer_email, order_id, status }`

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
