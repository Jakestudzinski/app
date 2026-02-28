# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce and marketing site with admin panel, loyalty system, referral contests, and dynamic pricing.

## Tech Stack
- **Frontend**: React, Tailwind CSS, Shadcn UI, React Router, Framer Motion
- **Backend**: FastAPI (Python), PyJWT, Motor (async MongoDB), BeautifulSoup4 (price scraping)
- **Database**: MongoDB
- **Integrations**: WooCommerce (checkout), SMTP/Hostinger (emails)

## What's Been Implemented

### Core Pages & E-commerce
- Age verification, Home, Shop, COA, Track Order, About, Contact, Privacy Policy
- Cart with individual + bulk ordering, WooCommerce checkout
- Free shipping on orders over $200, promo codes, dynamic pricing
- Payment method icons (10 methods), OOS items sorted last
- Confirmation email sent after payment (via webhook)

### Price Match Guarantee (Gold & Platinum Exclusive)
- Auto-verification via URL scraping + Manual verification (24hr admin review)
- **1 price match per week** rate limit (combined auto + manual)
- **Approved prices reflected** in product detail modal (gold PRICE MATCHED badge) and shopping cart
- Admin sets floor prices, preloaded responses (approved/denied/below threshold)
- **High-risk flagging**: same IP with >3 requests/day, large $, multiple accounts
- Email notifications include product name and matched price
- Prominently advertised on homepage + shop page
- Info modal with full details, process, criteria, eligibility

### Newsletter & Loyalty
- **Newsletter signup = 300 free reward points** (auto-awarded to existing customers)
- Same IP outlier detection for multiple signups
- Multi-tiered loyalty (Bronze/Silver/Gold/Platinum)
- 90-day referral contest; winner gets $200 in reward points

### Admin Panel
- Revenue Breakdown: Day/Week/Month/YTD
- Visitor tracking, inventory (qty, projected supply, reorder alerts)
- Product CRUD, Price Match queue with high-risk flags
- Email blast, promo codes, loyalty, referrals, reviews, etc.

## Credentials
- **Admin**: admin / Peptiderichgang

## Completed (Feb 2026)
- [x] All core pages + WooCommerce integration
- [x] Admin panel + visitor tracking + revenue breakdown
- [x] Loyalty system + dynamic pricing + referral contest
- [x] Price Match (auto + manual + rate limit + high-risk + reflected in cart/modal)
- [x] Newsletter 300pts bonus + IP outlier detection
- [x] Inventory management with projected supply
- [x] Product CRUD from admin
- [x] Privacy Policy page, payment icons, OOS sorted last
- [x] "View Trial Data" button on product cards (links to PubMed)
- [x] Rewards page (/rewards) - comprehensive loyalty program overview
- [x] Route for /rewards added to App.js (was missing, fixed Feb 28 2026)
- [x] "Rewards" link added to header navigation (Feb 28 2026)
- [x] Revenue dashboard only counts paid orders (Feb 28 2026)
- [x] Homepage COA card text cleaned up (Feb 28 2026)
- [x] Rewards page tiers fetched dynamically from API — admin tier/perk changes reflect on Rewards page (Feb 28 2026)
- [x] Admin loyalty tier config now includes editable perks per tier (Feb 28 2026)
- [x] Floor price split into single/bulk with conditional bulk field (Feb 28 2026)
- [x] Bulk price match checkbox on PriceMatchTool (Feb 28 2026)
- [x] WooCommerce payment amount fix: free shipping, loyalty discount, sale prices, promo+fee overlap (Feb 28 2026)
- [x] URL security scanner for price match submissions: SSL check, phishing detection, malware patterns, suspicious TLD/IP detection (Feb 28 2026)
- [x] "High Risk URL" admin action with security-themed rejection email (Feb 28 2026)

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity
- [x] Sale price flow fix: CartContext fetches live pricing, ProductCard quick-add uses sale price, WC subtotal+total override (Feb 28 2026)
- [x] Checkout payment retry mechanism for WC failures (Feb 28 2026)

## Backlog (P2)
- [ ] Refactor server.py into FastAPI routers (~2500 lines)
- [ ] Centralize product data (single source of truth)
