# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies. Must include 21+ age verification with terms agreement before entering. Uses WooCommerce for payment processing (external redirect to redpep.shop).

## User Personas
1. **Research Professionals** - Scientists, lab technicians, and researchers seeking high-purity peptides
2. **Industry Professionals** - Pharmaceutical and biotech professionals requiring research compounds
3. **Academic Researchers** - University researchers needing verified research materials
4. **Admin (Site Owner)** - Manages orders, tracks shipments, views subscribers, sends promotions

## What's Been Implemented

### Phase 1 - Core Site
- Age verification modal with 21+ requirement and terms checkbox
- Dark theme design with red/orange accents, Framer Motion animations
- All pages: Home, Shop, COA, About, Contact, Terms
- Footer with disclaimers and links, mobile responsive

### Phase 2 - Products & Commerce
- 30 real products (10 individual + 20 bulk-only), product detail modal
- Full shopping cart (CartContext + localStorage), checkout flow
- Order creation API, WooCommerce redirect for payment
- Newsletter signup, 18 verified COAs with masked client names
- Recently Viewed + Related Products features

### Phase 3 - Polish & Fixes
- Individual product images via CSS sprite sheet technique
- Support email corrected to support@redpep.shop
- Fixed age verification dropdown z-index

### Phase 4 - Admin Panel & Email
- Browser tab: "Red Pepper Labs | Research Peptides" with logo favicon
- Hostinger SMTP email integration (support@redpep.shop)
- Auto order confirmation emails, tracking emails, contact form emails
- Admin panel at /admin with JWT auth (admin/Peptiderichgang)
- Admin dashboard, orders, subscribers, messages pages

### Phase 5 - Advanced Features (February 2026)
- Email Blast System, Order Search & Date Filters, Analytics Dashboard
- Promo Code System, Customer Order Tracking, Email Templates Manager

### Phase 6 - Abandoned Cart Recovery (February 2026)
- Auto-save carts, admin management, individual/bulk reminders

### Phase 7 - Customer Accounts & Referral System (February 2026)
- Customer Registration/Login with JWT auth
- Account Page with Orders, Addresses, Profile tabs
- WooCommerce Referral System (automated, toggleable)
- Admin Referrals Page with stats, toggle, process rewards, activity logs
- WooCommerce webhook endpoint (fixed to accept pings)

### Phase 8 - Reviews & Welcome Back (February 2026)
- **Welcome Back Banner**: Personalized banner on homepage for logged-in customers
- **Customer Review System**:
  - Customers submit reviews (1-5 stars + text) from Account page "Reviews" tab
  - Auto-scrolling review carousel on homepage (after Features, before Products)
  - Only 3, 4, 5-star active reviews shown publicly
  - "Customers Rate Us: X.X/5" average rating badge
  - Review cards show stars, text, customer initials, date
- **Admin Review Management** (`/admin/reviews`):
  - Global toggle to pause/show all reviews on site
  - Pause/unpause individual reviews
  - Delete reviews permanently
  - Stats: Total, Active, Paused, Displayed
  - Shows customer email, rating, text, date for each review

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI (Python), PyJWT for admin & customer auth
- Database: MongoDB (collections: orders, newsletter_subscribers, contact_messages, promo_codes, email_templates, email_blasts, abandoned_carts, customers, referrals, referral_logs, reviews, app_settings)
- Email: Hostinger SMTP (smtplib, SSL port 465)
- State: React Context (cart, admin auth, customer auth), localStorage

## API Endpoints
### Public
- POST /api/newsletter/subscribe
- POST /api/contact
- POST /api/orders
- GET /api/orders/{order_id}
- POST /api/orders/lookup
- POST /api/promo-codes/validate
- GET /api/referral-program/status
- POST /api/webhooks/woocommerce
- GET /api/reviews (public, 3+ stars only)

### Customer Auth (JWT protected)
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me | PATCH /api/auth/me
- GET /api/auth/orders
- POST /api/auth/addresses | DELETE /api/auth/addresses/{id}
- GET /api/auth/reviews
- POST /api/reviews

### Admin (JWT protected)
- POST /api/admin/login | GET /api/admin/verify
- GET /api/admin/stats | GET /api/admin/analytics
- GET /api/admin/orders (search, filters)
- GET/PATCH/POST /api/admin/orders/{id}
- GET /api/admin/subscribers | GET /api/admin/messages
- POST /api/admin/email-blast | GET /api/admin/email-blasts
- GET/POST/DELETE /api/admin/email-templates
- GET/POST/DELETE /api/admin/promo-codes
- GET /api/admin/abandoned-carts + reminders
- POST /api/admin/referral-program/toggle
- GET /api/admin/referrals | GET /api/admin/referral-logs
- POST /api/admin/referrals/process-rewards
- GET /api/admin/reviews
- PATCH /api/admin/reviews/{id}/toggle
- DELETE /api/admin/reviews/{id}
- POST /api/admin/reviews/toggle-display

## Prioritized Backlog

### P1 - Potential Enhancements
- Blog/Research section
- Batch number lookup tool
- Live chat support integration

### P2 - Nice to Have
- Customer testimonials section
- Loyalty points system
