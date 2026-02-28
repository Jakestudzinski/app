# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce and marketing site with admin panel, loyalty system, referral contests, and dynamic pricing.

## Tech Stack
- **Frontend**: React, Tailwind CSS, Shadcn UI, React Router, Framer Motion
- **Backend**: FastAPI (Python), PyJWT, Motor (async MongoDB), BeautifulSoup4 (price scraping)
- **Database**: MongoDB
- **Integrations**: WooCommerce (checkout), SMTP/Hostinger (emails)

## What's Been Implemented

### Core Pages
- Age verification, Home (with launch countdown banner), Shop, COA, Track Order, About, Contact
- Customer accounts (register, login, profile, order history)
- Privacy Policy page (separate from Terms)

### E-commerce
- Cart with individual + bulk ordering
- Checkout -> WooCommerce payment integration
- Free shipping on orders over $200
- Promo codes, dynamic pricing overrides (admin-controlled sales)
- Quick reorder button on Account page
- Payment method icons (10 methods)
- OOS items sorted last within their category
- Confirmation email sent after payment processed (via WooCommerce webhook)

### Price Match Guarantee (Gold & Platinum Exclusive)
- **Auto-verification**: Scrapes competitor URL, extracts price, beats by $1
- **Manual verification**: When auto fails, customer submits URL + claimed price for manual review
- **24-hour manual review**: Admin reviews, approves/denies/marks below threshold
- **Preloaded admin responses**: Automated response texts for approved, denied, below_threshold
- **Email notifications**: Customer emailed on admin response
- **Admin Price Match page**: Request queue, filters (pending/approved/denied/all), match log
- **Floor prices**: Admin sets minimum per product; prices below floor get rejection message
- **Match count**: Total successful matches displayed in small print on all price match UI
- **Prominent marketing**: Large homepage banner ("THIS MAKES US DIFFERENT"), shop page banner
- **Exclusivity**: Only Gold (2000+ pts) & Platinum (5000+ pts) members, teasers for others

### Product Details
- Modal 12% smaller with visible X close button
- Trial data button (auto-generates PubMed URL, admin can override)
- Restock date shown for out-of-stock items

### Admin Panel
- **Revenue Breakdown**: Day, Week, Month, YTD revenue cards on dashboard
- **Unique Visitor tracking** with trend comparisons
- **Inventory management**: quantity tracking, projected days of supply, reorder alerts
- **Product Management (CRUD)**: Add new products with name, picture, description, pricing
- **Price Match management**: Request queue, floor prices, match log, preloaded responses
- Email blast (Write + HTML modes), promo codes, loyalty, referrals, reviews, etc.

### Loyalty & Referrals
- Multi-tiered loyalty points (Bronze/Silver/Gold/Platinum)
- 90-day referral contest; winner gets $200 in reward points

## Credentials
- **Admin**: admin / Peptiderichgang
- **Test Gold customer**: pricematch_test@test.com / Test1234

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration
- [x] Admin panel with full CRUD + visitor tracking
- [x] Loyalty points system + dynamic pricing
- [x] Social media referral contest
- [x] Free shipping over $200
- [x] Privacy Policy page
- [x] Payment method icons
- [x] Product detail modal improvements
- [x] OOS items sorted last + admin restock date
- [x] Admin inventory: quantities, projected supply, reorder alerts
- [x] Admin Product Management (CRUD)
- [x] Confirmation email moved to webhook
- [x] Admin Dashboard Revenue Breakdown (YTD/Month/Week/Day)
- [x] Price Match auto-verification
- [x] Price Match manual verification with 24hr admin review
- [x] Admin Price Match page with preloaded responses
- [x] Price match count displayed everywhere
- [x] Custom products appear in shop page

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers (~2300 lines)
- [ ] Centralize product data (single source of truth)
- [ ] Price match integration with cart/checkout (auto-apply matched prices)
