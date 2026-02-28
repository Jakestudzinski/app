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
- Payment method icons (Visa, MC, Amex, Discover, Apple/Google Pay, WooPay, Klarna, Affirm, Afterpay)
- OOS items sorted last within their category
- Confirmation email sent after payment processed (via WooCommerce webhook)

### Price Match Guarantee (Gold & Platinum Exclusive)
- Customer enters competitor product URL in product detail modal
- System scrapes competitor page (4 strategies: schema.org, meta, CSS, regex)
- Beats competitor price by $1, applied to customer's cart for 24 hours
- Admin sets "rock bottom" floor price per product
- If competitor price < floor: apology + suggestion to use reward points
- If URL can't be verified: clear error message
- Prominently advertised on homepage ("THIS MAKES US DIFFERENT") and shop page
- Non-Gold members see teaser encouraging them to level up

### Product Details
- Modal 12% smaller (max-w-[590px]) with visible X close button
- Trial data button (auto-generates PubMed search URL, admin can override)
- Restock date shown for out-of-stock items
- Related products, recently viewed, COA indicator

### Admin Panel
- **Revenue Breakdown**: Day, Week, Month, YTD revenue cards on dashboard
- **Unique Visitor tracking** with trend comparisons
- Dashboard with split analytics: Top Single Vials & Top Bulk Orders
- Order management, product inventory & pricing control
- **Inventory management**: quantity tracking, projected days of supply, reorder alerts
- **Product Management (CRUD)**: Add new products with name, picture, description, pricing
- **Price Match Floor Prices**: Set minimum price per product
- **Price Match Log**: View all price match requests and outcomes
- Trial data URL per product
- Restock date for OOS items
- Email blast (Write + HTML modes), promo codes
- Review moderation, contact message management with IP ban
- Loyalty points adjustment with auto email notification

### Loyalty & Referrals
- Multi-tiered loyalty points (Bronze -> Platinum)
- 90-day referral contest; winner gets $200 in reward points
- Public leaderboard, share buttons

## Credentials
- **Admin**: admin / Peptiderichgang

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration
- [x] Admin panel with full CRUD + visitor tracking
- [x] Loyalty points system + dynamic pricing
- [x] Social media referral contest
- [x] Free shipping over $200
- [x] Privacy Policy page
- [x] Payment method icons on shop page
- [x] Product detail modal: smaller + X button + trial data + restock date
- [x] OOS items sorted last
- [x] Admin inventory: quantities, projected supply, reorder alerts
- [x] Admin Product Management (CRUD)
- [x] Confirmation email moved to webhook
- [x] **Admin Dashboard Revenue Breakdown (YTD, Month, Week, Day)**
- [x] **Price Match Guarantee Tool (Gold & Platinum exclusive)**
- [x] **Price Match promotional banners (homepage + shop)**
- [x] **Admin floor price controls for Price Match**

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers (~2200 lines)
- [ ] Centralize product data (single source of truth)
- [ ] Price match integration with cart/checkout (apply matched price at checkout)
