# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies with WooCommerce payment processing.

## What's Been Implemented

### Phase 1-9 (Previous Sessions)
- Full site with all core pages, 30 products, WooCommerce checkout, admin panel, customer accounts

### Phase 10-11 - Loyalty & UI (February 2026)
- Tiered loyalty points system (Bronze/Silver/Gold/Platinum), fiery animation, badge cleanup

### Phase 12-16 - Social Referral Contest System (February 2026)
- Social media referral claims (90-day IP-enforced cooldown, 33% off single vial)
- 90-day contest (starts 03/01/2026) — top referrer wins free vial
- Admin contest management, automated emails, customer percentile ranking
- Public homepage leaderboard with share buttons (Twitter intent + TikTok clipboard)
- **Referral link shortener**: `/r/{CODE}` redirects to `/?ref=CODE`, auto-stores in localStorage
  - Referral modal shows full short link (e.g., `site.com/r/ABC123`) with copy button
  - Share buttons use short links instead of raw codes in pre-filled posts

## Prioritized Backlog
### P1
- Blog/Research section
- Batch number lookup tool
### P2
- Live chat support
