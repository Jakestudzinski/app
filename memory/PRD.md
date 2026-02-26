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
- Welcome back banner, customer review system, admin review management

### Phase 9 - Product Images & Checkout (February 2026)
- All 30 products have dedicated individual photos
- Seamless WooCommerce checkout via REST API at checkout.redpep.shop

### Phase 10 - Loyalty Points System & COA Fix (February 2026)
- COA Page: Added "Client" column showing pre-masked client names
- Loyalty Points System with backend, customer account, checkout redemption, admin management

### Phase 11 - Tiered Loyalty & UI Cleanup (February 2026)
- Removed "Research Only" badge from all product cards and detail modal
- Fiery flame animation on "RESEARCH" in "RESEARCH PEPTIDES" heading
- Tiered Loyalty Levels: Bronze (0pts, 1x) -> Silver (500pts, 1.25x) -> Gold (2000pts, 1.5x) -> Platinum (5000pts, 2x)

### Phase 12 - Referral Program Modal (February 2026)
- Replaced "Shop Now" button with "Referrals" button in header (desktop + mobile)
- Full referral modal explaining the program:
  - 4-step process: Get code -> Post on TikTok/Twitter -> Send proof -> Receive 33% off
  - Social handles: @redpepshop (TikTok), @redpeplabs (Twitter/X)
  - Shows unique referral code for logged-in users with copy button
  - Sign-in prompt for non-logged-in users
  - Rules & Terms: 33% off single vial, cannot combine with other promos, post must be public 7+ days
- New API endpoint: GET /api/auth/referral-code

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI, PyJWT, MongoDB, SMTP (Hostinger)
- WooCommerce: REST API at checkout.redpep.shop

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
