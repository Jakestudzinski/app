# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies with WooCommerce payment processing.

## What's Been Implemented

### Phase 1-9 (Previous Sessions)
- Full site: Home, Shop, COA, About, Contact, Terms with 21+ age verification
- 30 products with images, cart, checkout (seamless WooCommerce redirect), newsletter
- Admin panel: dashboard, orders, subscribers, messages, email blast, promo codes, abandoned carts
- Customer accounts with JWT auth, referral system, review system, inventory management

### Phase 10-11 - Loyalty & UI (February 2026)
- Loyalty points system with tiered levels (Bronze/Silver/Gold/Platinum)
- COA client name masking fix, fiery flame animation, badge cleanup

### Phase 12-15 - Social Referral Contest System (February 2026)
- Social media referral claims with 90-day IP-enforced cooldown
- 90-day contest (starts 03/01/2026) — top referrer wins free vial (shipping only)
- Admin: approve/reject claims, add buys, leaderboard, one-click winner code
- Automated emails: approval (33% code) and winner (free vial code)
- Customer percentile ranking with motivational messaging
- **Public homepage leaderboard** showing top 3 anonymized referrers
- **Removed "Made with Emergent" badge**

## Key API Endpoints
- GET /api/referral-leaderboard (public, anonymized top 3)
- POST /api/auth/social-referral-claim | GET /api/auth/social-referral-status
- GET /api/admin/referral-analytics | /referral-contest | /referral-contest/winners
- POST /api/admin/referral-contest/generate-winner-code
- POST /api/admin/social-referral-claims/{id}/approve|reject|add-buy

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
