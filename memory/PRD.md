# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies. Must include 21+ age verification with terms agreement before entering. Uses WooCommerce for payment processing (external redirect to redpep.shop).

## User Personas
1. **Research Professionals** - Scientists, lab technicians, and researchers seeking high-purity peptides
2. **Industry Professionals** - Pharmaceutical and biotech professionals requiring research compounds
3. **Academic Researchers** - University researchers needing verified research materials
4. **Admin (Site Owner)** - Manages orders, tracks shipments, views subscribers, responds to inquiries

## Core Requirements
- 21+ age verification gate with terms agreement
- Dark theme with red/orange fiery accents
- Professional, scientific aesthetic
- Research-only disclaimers throughout
- COA (Certificates of Analysis) page with masked client names
- Mobile responsive design
- Pages: Home, Shop, COA, About, Contact, Terms
- Full shopping cart & checkout (payment via external WooCommerce)
- Newsletter signup (stored in MongoDB)
- Individual product images cropped from composite vial grid
- Support email: support@redpep.shop
- Admin panel with order management, subscriber list, contact messages
- Auto order confirmation and tracking emails via Hostinger SMTP

## What's Been Implemented

### Phase 1 - Core Site (January 2026)
- Age verification modal with 21+ requirement and terms checkbox
- Dark theme design with red/orange accents
- Sticky glass-effect header with navigation
- Research disclaimer banner
- Home page with hero section, features, featured products, stats, FAQ
- Shop page with search, category filter, sorting, grid/list view
- COA page with searchable certificates table + viewer modal
- About page with mission, values, quality promise
- Contact page with form and contact info
- Terms & Conditions page
- Footer with disclaimers and links
- Mobile responsive design
- Framer Motion animations

### Phase 2 - Products & Commerce (February 2026)
- 30 real products (10 individual + 20 bulk-only)
- Product detail popup modal with Related Products section
- Individual and bulk pricing
- Full shopping cart with CartContext (localStorage persistence)
- Cart slideout, cart page, checkout page
- Order creation API (saved to MongoDB)
- Redirect to WooCommerce for payment
- Newsletter signup (frontend + backend API)
- 18 verified COAs with masked client names
- Recently Viewed products section on Shop page

### Phase 3 - Polish & Fixes (February 2026)
- Individual product images via CSS sprite sheet technique
- COA client names pre-masked in data
- Support email corrected to support@redpep.shop across all pages
- Fixed age verification dropdown z-index
- Recently Viewed + Related Products features

### Phase 4 - Admin Panel & Email (February 2026)
- Browser tab title: "Red Pepper Labs | Research Peptides" with logo favicon
- Hostinger SMTP email integration (support@redpep.shop)
- Auto order confirmation emails with full order details
- Contact form sends real emails to support@redpep.shop
- Admin panel at /admin with JWT authentication (admin/Peptiderichgang)
- Admin dashboard with stats (orders, revenue, subscribers, messages)
- Admin orders page: view all orders, expand details, change status/payment status, add tracking numbers (sends shipping email), resend confirmation emails, add notes
- Admin subscribers page: view all newsletter subscribers, search, CSV export
- Admin messages page: view all contact form submissions

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion, React Router
- Backend: FastAPI (Python), PyJWT for admin auth
- Database: MongoDB (orders, newsletter_subscribers, contact_messages)
- Email: Hostinger SMTP (smtplib, SSL port 465)
- State: React Context (cart, admin auth), localStorage (age verification, cart persistence, admin token)
- Payment: External WooCommerce redirect (redpep.shop)
- Images: CSS sprite sheet technique for product vials

## API Endpoints
### Public
- POST /api/newsletter/subscribe - Newsletter signup
- POST /api/contact - Contact form submission (sends email)
- POST /api/orders - Create order (sends confirmation email)
- GET /api/orders/{order_id} - Get order by ID

### Admin (JWT protected)
- POST /api/admin/login - Admin authentication
- GET /api/admin/verify - Verify token
- GET /api/admin/stats - Dashboard statistics
- GET /api/admin/orders - List all orders
- GET /api/admin/orders/{order_id} - Get specific order
- PATCH /api/admin/orders/{order_id}/status - Update order/payment status
- POST /api/admin/orders/{order_id}/tracking - Add tracking number (sends email)
- POST /api/admin/orders/{order_id}/resend-confirmation - Resend order email
- POST /api/admin/orders/{order_id}/notes - Add admin note
- GET /api/admin/subscribers - List newsletter subscribers
- GET /api/admin/messages - List contact messages

## DB Schema
- **orders**: orderId, customer, shippingAddress, items, subtotal, shippingCost, total, status, paymentStatus, trackingNumber, carrier, notes[], createdAt
- **newsletter_subscribers**: email, subscribed_at, source, is_active
- **contact_messages**: name, email, inquiryType, subject, message, createdAt, status

## Prioritized Backlog

### P1 - Potential Enhancements
- Blog/Research section
- Batch number lookup tool
- Live chat support integration

### P2 - Nice to Have
- Customer testimonials section
- Affiliate/referral program
- Loyalty points system
- Email blast to all subscribers from admin panel
