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
- **Email Blast System**: Admin can compose and send promotional emails to all active subscribers with HTML body, preview, save/load templates, and send history
- **Order Search & Date Filters**: Admin orders page has search by order ID/name/email, status filter, date range filters (from/to), clear filters button
- **Analytics Dashboard**: Top selling products with bar charts, daily order trends with revenue, order status breakdown widget
- **Promo Code System**: Admin CRUD for promo codes (percentage/fixed discount, min order, max uses, usage tracking). Checkout page has promo code input with Apply and discount display
- **Customer Order Tracking**: Public /track-order page where customers enter order ID + email to see status, tracking info, and items
- **Email Templates Manager**: Save reusable email blast templates, load from saved templates, delete templates

### Phase 6 - Abandoned Cart Recovery (February 2026)
- **Auto-save**: Cart automatically saved to DB when customer enters email at checkout (onBlur)
- **Auto-convert**: Cart marked as "converted" when order completes successfully
- **Admin Page** (`/admin/abandoned-carts`): View all abandoned carts with stats
- **Individual/Bulk Reminders**: Send targeted or bulk reminder emails
- **Smart Subject Lines**: 3 different email subject lines based on reminder count
- **Dashboard Integration**: Abandoned Carts count shown on admin dashboard

### Phase 7 - Customer Accounts & Referral System (February 2026)
- **Customer Registration/Login**: JWT-based customer auth (separate from admin auth)
- **Customer Account Page** (`/account`): Orders, Addresses, Profile tabs
- **Profile Management**: Edit name, phone; view member since date
- **Address Book**: Add/delete saved shipping addresses
- **Order History**: View all past orders with expandable details and tracking info
- **Header Integration**: Account icon in header, links to /auth or /account based on login state
- **Auth Page** (`/auth`): Combined login/register form with toggle
- **WooCommerce Referral System**: Automated referral program (toggleable by admin)
  - Post-purchase referral link generation and email
  - 33% discount reward after 7-day verification period
  - Admin management page with stats, toggle, process rewards, activity logs
  - WooCommerce webhook endpoint for order verification
- **Admin Referrals Page** (`/admin/referrals`): Toggle program, view referrals, process rewards, activity log

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI (Python), PyJWT for admin & customer auth
- Database: MongoDB
- Email: Hostinger SMTP (smtplib, SSL port 465)
- State: React Context (cart, admin auth, customer auth), localStorage
- Background Jobs: apscheduler for referral reward processing

## API Endpoints
### Public
- POST /api/newsletter/subscribe
- POST /api/contact (sends email)
- POST /api/orders (sends confirmation email, supports promo codes)
- GET /api/orders/{order_id}
- POST /api/orders/lookup (order ID + email)
- POST /api/promo-codes/validate
- GET /api/referral-program/status
- POST /api/webhooks/woocommerce

### Customer Auth (JWT protected)
- POST /api/auth/register
- POST /api/auth/login
- GET /api/auth/me
- PATCH /api/auth/me
- GET /api/auth/orders
- POST /api/auth/addresses
- DELETE /api/auth/addresses/{id}

### Admin (JWT protected)
- POST /api/admin/login | GET /api/admin/verify
- GET /api/admin/stats | GET /api/admin/analytics
- GET /api/admin/orders (search, status, dateFrom, dateTo params)
- GET/PATCH/POST /api/admin/orders/{id} (status, tracking, notes, resend)
- GET /api/admin/subscribers
- GET /api/admin/messages
- POST /api/admin/email-blast | GET /api/admin/email-blasts
- GET/POST/DELETE /api/admin/email-templates
- GET/POST/DELETE /api/admin/promo-codes
- GET /api/admin/abandoned-carts + send reminders
- POST /api/admin/referral-program/toggle
- GET /api/admin/referrals | GET /api/admin/referral-logs
- POST /api/admin/referrals/process-rewards

## Prioritized Backlog

### P1 - Potential Enhancements
- Blog/Research section
- Batch number lookup tool
- Live chat support integration

### P2 - Nice to Have
- Customer testimonials section
- Loyalty points system
