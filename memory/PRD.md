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

### Phase 12-14 - Social Referral Contest System (February 2026)
- **Social Media Referral Claims**: Submit TikTok/Twitter posts for 33% off single vial
- **90-Day Cooldown**: Enforced by email AND IP logging
- **90-Day Referral Contest** (starts 03/01/2026): Top referrer wins free vial (shipping only)
- **Admin Contest Management**: Approve/reject claims, add referred buys, leaderboard, one-click winner code
- **Referral Analytics**: Total claims, platform breakdown, cycle stats
- **Automated Emails**: Approval email with 33% code, winner email with free vial code
- **Customer Percentile Ranking**: Rank, progress bar, motivational messaging in referral popup
- **Updated Rules**: 90-day cooldown, cannot combine with other promos, IP tracked

## Key API Endpoints
### Social Referral
- POST /api/auth/social-referral-claim (IP + 90-day enforcement)
- GET /api/auth/social-referral-status (includes contest percentile/rank)
- GET /api/admin/referral-analytics
- GET /api/admin/referral-contest (leaderboard)
- GET /api/admin/referral-contest/winners
- POST /api/admin/referral-contest/generate-winner-code (sends email)
- POST /api/admin/social-referral-claims/{id}/approve (sends email) | reject | add-buy

## Key DB Collections
- **social_referral_claims**: `{ id, email, ip, platform, postUrl, status, contestCycleId, referredBuys, promoCode }`
- **contest_winners**: `{ id, email, contestCycleId, promoCode, awardedBy, awardedAt, year }`

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
