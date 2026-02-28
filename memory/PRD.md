# Red Pepper Labs - Product Requirements Document

## Original Problem Statement
Build a professional and trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full-featured e-commerce and marketing site with admin panel, loyalty system, referral contests, and dynamic pricing.

## Tech Stack
- **Frontend**: React, Tailwind CSS, Shadcn UI, React Router, Framer Motion
- **Backend**: FastAPI (Python), PyJWT, Motor (async MongoDB)
- **Database**: MongoDB
- **Integrations**: WooCommerce (checkout), SMTP/Hostinger (emails)

## What's Been Implemented

### Core Pages
- Age verification, Home (with launch countdown banner), Shop, COA, Track Order, About, Contact
- Customer accounts (register, login, profile, order history)
- Privacy Policy page (separate from Terms)
- Fiery flame text animation on Shop "RESEARCH" heading

### E-commerce
- Cart with individual + bulk ordering
- Checkout -> WooCommerce payment integration
- **Free shipping on orders over $200** (displayed on shop page + checkout hints)
- Promo codes, dynamic pricing overrides (admin-controlled sales)
- Quick reorder button on Account page
- **Payment method icons** on shop page: Visa, Mastercard, Amex, Discover, Apple Pay, Google Pay, WooPay, Klarna, Affirm, Afterpay
- **OOS items sorted last** within their purchase type category
- **Confirmation email sent after payment processed** (via WooCommerce webhook, not before)

### Product Details
- Modal 12% smaller (max-w-[590px]) with visible X close button
- Trial data button (links to research data or shows "No trial data available")
- Restock date shown for out-of-stock items
- Related products, recently viewed, COA indicator

### Admin Panel
- **Unique Visitor tracking** -- total/day/week/month with trend comparisons + clickable daily log
- Dashboard with split analytics: Top Single Vials & Top Bulk Orders
- Order management, product inventory & pricing control (with display name editing)
- **Inventory management**: quantity tracking, projected days of supply, reorder alerts (< 14 days)
- **Product Management (CRUD)**: Add new products with name, picture, description, pricing, trial data URL
- **Trial data URL** per product with suggested PubMed link
- **Restock date** for OOS items (visible to customers)
- Low-stock toggle, subscriber management, email blast (Write + HTML modes), promo codes
- Review moderation, contact message management with IP ban & delete
- Abandoned cart tracking
- Loyalty points adjustment with auto email notification

### Loyalty & Referrals
- Multi-tiered loyalty points (Bronze -> Platinum)
- 90-day referral contest; winner gets $200 in reward points
- Public leaderboard, share buttons, URL shortener

### Shop Badges
- NEW (blue), LOW STOCK (orange pulsing), SALE (% off), OUT OF STOCK, BULK ONLY
- Product type filter: All / Individual Only / Bulk Only

### COA Page
- Client names masked (first letter + asterisks + last letter)
- All COA image mappings corrected

## Credentials
- **Admin**: admin / Peptiderichgang

## Completed Tasks (Feb 2026)
- [x] All core pages and customer journey
- [x] WooCommerce checkout integration (fixed shippingAddress key bug)
- [x] Admin panel with full CRUD + visitor tracking
- [x] Loyalty points system + dynamic pricing
- [x] Social media referral contest + leaderboard
- [x] Contest prize: $200 in reward points
- [x] Admin IP ban + message delete
- [x] Split top products widget: Single Vials & Bulk
- [x] Product images updated (GLP-2, GLP-3, 5-Amino-1MQ)
- [x] Admin product display name editing + low-stock toggle
- [x] COA client name masking + image swaps fixed
- [x] NEW badge + LOW STOCK badge
- [x] Quick reorder button on Account page
- [x] Individual Only product filter (bulk kept)
- [x] Launch countdown banner (March 6 -> auto-remove March 26)
- [x] Free shipping over $200 (backend + prominent UI)
- [x] Admin visitor tracking with trends + clickable log
- [x] Login error message fix
- [x] About page: removed "Third-party verified" -> "Independent Verification"
- [x] Footer: removed "Florida, USA" location
- [x] Admin loyalty points adjustment auto-sends email notification
- [x] Email Blast tool: Write mode + HTML mode toggle
- [x] Loyalty points redeemable at checkout (verified)
- [x] Payment method icons on shop page (10 methods)
- [x] Privacy Policy page (separate from Terms, footer link fixed)
- [x] Product detail modal: 12% smaller + X close button
- [x] OOS items sorted last in shop listing
- [x] Admin restock date for OOS items (customer-facing)
- [x] Admin inventory quantities with projected days of supply + reorder alerts
- [x] Admin Product Management (CRUD) - add new products with picture/description
- [x] Trial data button in product details (admin-configurable URL per product)
- [x] Confirmation email moved to WooCommerce webhook (after payment)

## Upcoming Tasks (P1)
- [ ] Blog/Research Section for SEO & engagement
- [ ] Batch Number Lookup Tool for product authenticity

## Backlog (P2)
- [ ] Refactor server.py into multiple FastAPI routers (~2000 lines)
- [ ] Centralize product data (single source of truth)
- [ ] Custom products from admin should appear in shop page (currently only in DB)
