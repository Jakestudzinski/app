# Red Pepper Labs - Product Requirements Document

## CRITICAL: Post-Fork Data Migration
**EVERY TIME this project is forked, the agent MUST pull live data from redpep.shop before doing anything else.**
The live site has the real data that may not be in the forked database. Steps:
1. Login to live admin: `POST https://redpep.shop/api/admin/login`
2. Pull all data: partners, promo codes, pricing, stock, subscribers, visitor IPs
3. Import into the correct DB (check `DB_NAME` in backend/.env — currently `redpepperlabs`)
4. Include passwordHash for partners (admin API strips it — use direct DB query or set new passwords)
5. Re-export seed_data.json via `export_seed_data(db)`

**Partner default passwords** (set during migration, user should update):
All partners have their username as the default password (e.g., karen/karen, prettipeppa/prettipeppa).
Admin can reset any partner password from the admin Partners page (edit > "New password" field).

## Data Persistence
The `seed_data.json` file in `/app/backend/` stores ALL 27 collections:
- Partners (with passwordHash), Promo codes, Product pricing, Product stock
- Newsletter subscribers, Customers (with reward points), Loyalty transactions
- Partner commissions, Partner payouts, Partner clicks
- App settings, Orders, Reviews, Custom products
- Visitors, Visitor logs (NEVER reset), Google clicks (NEVER reset)
- Contact messages, Price match requests/log/floors
- Referral logs, Contest winners, SEO settings, Abandoned carts

Auto-imported on deployment if collections are empty. Auto-exported on every admin change.

## Core Architecture
- **Frontend**: React (port 3000) with Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI (port 8001) with MongoDB (DB_NAME from .env)
- **Domain**: redpep.shop
- **Third-party**: Stripe (payment gateway), BTC (legacy payment), SMTP (Hostinger), ipapi.co (geolocation)

## Payment System
- **Primary**: Stripe via payment gateway (`PAYMENT_GATEWAY_URL` + `PAYMENT_GATEWAY_SECRET`)
- **Fallback (dev)**: Direct Stripe via `STRIPE_SECRET_KEY` + `STRIPE_PUBLISHABLE_KEY`
- **Legacy**: BTC payments still available as alternative payment method
- **Key files**: `backend/routers/payment_gateway.py`, `frontend/src/components/StripePaymentForm.jsx`, `frontend/src/pages/CheckoutSuccess.jsx`
- **Required .env vars**: `PAYMENT_GATEWAY_URL`, `PAYMENT_GATEWAY_SECRET`, `SITE_URL` (for redirect URLs)

## Routes
- `/partner` AND `/partners` both resolve to the Partner Portal (login + dashboard)
- `/admin` resolves to Admin login/dashboard
- `/shop` resolves to the store
- `/checkout` resolves to the checkout page (Stripe/BTC payment method selector)
- `/checkout/success` resolves to the Stripe redirect payment success page

## Key Credentials
- **Admin**: admin / newpassword (2FA required via email to tverrett@gmail.com)
- **Partners**: username = password (karen/karen, prettipeppa/prettipeppa, etc.)

## Prioritized Backlog
### P1
- Centralize Product Data — replace static productData.js with GET /api/products
- Batch Number Lookup Tool — customer-facing product authenticity verification
### P2
- Admin UI for Hidden IPs — manage hidden IPs from admin panel instead of hardcoded
- Blog/Research section (deferred indefinitely)

## Completed (Latest)
- 2026-03-12: Stripe Payment Gateway Integration — Replaced BTC-only checkout with dual payment method system. New backend router `/api/payment/create-intent`, `/api/payment/confirm-stripe-payment`, `/api/webhooks/payment-gateway`. New frontend StripePaymentForm component with Stripe Elements (dark theme). CheckoutPage now has payment method selector (Credit/Debit Card default, Bitcoin alternative). CheckoutSuccess page handles redirect-based payments. Orders with paymentMethod=stripe skip BTC generation. All 9 backend tests + full frontend verification passed.
- 2026-03-11: Admin Password Change + 2FA — Admin can change password from dashboard (stored in DB, persisted). Login now requires email 2FA: 6-digit code sent to tverrett@gmail.com on every login. Code expires in 10 minutes. Clean 2-step login UI with back button.
- 2026-03-11: Mark as Paid + Partial Shipments — General "Mark as Paid" button for any unpaid order (list + drawer). Partial shipment system: select items per shipment, each gets its own tracking email with item list and shipment label (e.g. "Shipment 1 of 3"). Status auto-updates: partially_shipped -> shipped. Shipment history displayed in order drawer.
- 2026-03-09: BTC Payment Confirmation Flow — Admin can confirm BTC received via green button in order drawer + Bitcoin icon in order list. Triggers confirmation email to customer. Order tracking & account pages show payment status (Awaiting/Confirmed). Checkout instructs customers to screenshot transaction and email support@redpep.shop.
- 2026-03-09: BTC Direct Payment — Replaced WooCommerce checkout with direct Bitcoin payment. Checkout shows QR code, exact BTC amount (live price from Blockchain.info/Kraken/Bitfinex), copy buttons, payment instructions.
- 2026-03-08: Customer Broadcast Banner, WooCommerce status light, Data persistence hardened (27 collections), P0 checkout bug fix
- 2026-03-07: Average age on dashboards, DOB logging fix, Access code toggle, Order ban system, Site access code gate
- 2026-03-05: Partner portal, Inventory sync, Promo code deletion fix, Product persistence, Default product image, Visitor feed sorting, Featured compounds pricing, Partner password change, Partner login routing
