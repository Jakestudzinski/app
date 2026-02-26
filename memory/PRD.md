# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies with WooCommerce payment processing.

## What's Been Implemented

### Phase 1-9 (Previous Sessions)
- Full site: Home, Shop, COA, About, Contact, Terms with 21+ age verification
- 30 products with images, cart, checkout (seamless WooCommerce redirect), newsletter
- Admin panel: dashboard, orders, subscribers, messages, email blast, promo codes, abandoned carts
- Customer accounts with JWT auth, referral system, review system, inventory management
- SMTP email integration, order tracking, analytics

### Phase 10-11 - Loyalty & UI (February 2026)
- Loyalty points system with tiered levels (Bronze/Silver/Gold/Platinum)
- COA client name masking fix
- Removed "Research Only" badge, added fiery flame animation on "RESEARCH" heading

### Phase 12-13 - Referral System Overhaul (February 2026)
- **Social Media Referral Claims**: Customers submit TikTok/Twitter posts for 33% off single vial
- **90-Day Cooldown**: Enforced by email AND IP logging — one claim per 90 days
- **90-Day Referral Contest** (starts 03/01/2026):
  - Running tally of who generates the most buys from social referrals
  - Leaderboard in admin panel sorted by referred purchases
  - Winner gets a free vial of choice (shipping only)
  - Tally clears every 90 days, yearly winner log preserved
- **Admin One-Click Winner Code**: Generates WINNER-xxxxx code (100% off, single vial, 1 use)
- **Admin Claim Management**: Approve/Reject claims, add referred buys, view analytics
- **Referral Analytics Dashboard**: Total claims, pending, approved, platform breakdown, cycle stats
- **Updated Referral Modal**: 3-step process, contest explanation, claim submission form, rules

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI, PyJWT, MongoDB, SMTP (Hostinger)
- WooCommerce: REST API at checkout.redpep.shop

## Key API Endpoints
### Social Referral (NEW)
- POST /api/auth/social-referral-claim (IP + 90-day enforcement)
- GET /api/auth/social-referral-status
- GET /api/admin/referral-analytics
- GET /api/admin/referral-contest (leaderboard)
- GET /api/admin/referral-contest/winners
- POST /api/admin/referral-contest/generate-winner-code
- POST /api/admin/social-referral-claims/{id}/approve|reject|add-buy

## Key DB Collections (NEW)
- **social_referral_claims**: `{ id, email, ip, platform, postUrl, status, contestCycleId, referredBuys, promoCode, createdAt }`
- **contest_winners**: `{ id, email, contestCycleId, promoCode, awardedBy, awardedAt, year }`

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
