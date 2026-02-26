# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies with WooCommerce payment processing.

## What's Been Implemented

### Phase 1-9 (Previous Sessions)
- Full site with all core pages, 30 products, WooCommerce checkout, admin panel, customer accounts

### Phase 10-11 - Loyalty & UI (February 2026)
- Tiered loyalty points system (Bronze/Silver/Gold/Platinum), fiery animation, badge cleanup

### Phase 12-16 - Social Referral Contest System (February 2026)
- Social media referral claims (90-day IP-enforced cooldown)
- 90-day contest (starts 03/01/2026) — top referrer wins $200 store credit
- Admin contest management, automated emails, customer percentile ranking
- Public homepage leaderboard with share buttons (Twitter + TikTok)
- Referral link shortener: `/r/{CODE}` auto-applies referral

### Phase 17 - Admin Pricing Control & Referral Updates (February 2026)
- **Admin Pricing Control**: Full pricing management for all 30 products
  - Edit single and bulk prices per product from admin panel
  - Sale checkbox boldly marks products as on sale
  - Frontend shows SALE badge with % off when price decreases
  - Strikethrough original + red sale price on cards and modals
  - Price increases do NOT show % (only discounts)
- **Referral Popup Updated**:
  - Clearly states: "When someone buys through your link, you earn 33% off"
  - 33% applies to single vial OR bulk ordering (not just single)
  - Contest prize: $200 store credit (not free vial)
- **GLP-3 10mg image replaced** with user-provided image

## Key API Endpoints
- GET /api/pricing (public) — returns all pricing overrides
- POST /api/admin/pricing/{product_id} — save singlePrice, bulkPrice, onSale
- GET /api/admin/pricing — admin view of all overrides

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
