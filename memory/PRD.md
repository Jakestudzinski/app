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
- GET /api/reviews

### Customer Auth
- POST /api/auth/register | POST /api/auth/login
- GET/PATCH /api/auth/me | GET /api/auth/orders | GET /api/auth/reviews
- POST /api/auth/addresses | DELETE /api/auth/addresses/{id}
- POST /api/reviews

### Admin
- Full CRUD for orders, subscribers, messages, email blasts, templates, promo codes
- Abandoned carts, referrals, reviews management
- GET/PATCH/DELETE /api/admin/reviews | POST /api/admin/reviews/toggle-display

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
- Loyalty points system
