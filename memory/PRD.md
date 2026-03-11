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
The `seed_data.json` file in `/app/backend/` stores ALL 25 collections:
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
- **Third-party**: WooCommerce (checkout/payments), SMTP (Hostinger), ipapi.co (geolocation)

## Routes
- `/partner` AND `/partners` both resolve to the Partner Portal (login + dashboard)
- `/admin` resolves to Admin login/dashboard
- `/shop` resolves to the store

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partners**: username = password (karen/karen, prettipeppa/prettipeppa, etc.)

## Prioritized Backlog
### P1
- Centralize Product Data — replace static productData.js with GET /api/products
- Batch Number Lookup Tool — customer-facing product authenticity verification
### P2
- Blog/Research section (deferred indefinitely)

## Completed (Latest)
- 2026-03-11: Admin Password Change + 2FA — Admin can change password from dashboard (stored in DB, persisted). Login now requires email 2FA: 6-digit code sent to tverrett@gmail.com on every login. Code expires in 10 minutes. Clean 2-step login UI with back button.
- 2026-03-11: Mark as Paid + Partial Shipments — General "Mark as Paid" button for any unpaid order (list + drawer). Partial shipment system: select items per shipment, each gets its own tracking email with item list and shipment label (e.g. "Shipment 1 of 3"). Status auto-updates: partially_shipped → shipped. Shipment history displayed in order drawer.
- 2026-03-09: BTC Payment Confirmation Flow — Admin can confirm BTC received via green button in order drawer + Bitcoin icon in order list. Triggers confirmation email to customer. Order tracking & account pages show payment status (Awaiting/Confirmed). Checkout instructs customers to screenshot transaction and email support@redpep.shop.
- 2026-03-09: BTC Direct Payment — Replaced WooCommerce checkout with direct Bitcoin payment (address: 3PovuoNcr7rVcY5xqehLr32acjLATcXED7). Checkout now shows QR code, exact BTC amount (live price from Blockchain.info/Kraken/Bitfinex), copy buttons for address & amount, payment instructions. Admin status light updated to "BTC Payments". Retry-payment endpoint refreshes BTC price. All 6 backend tests + frontend verified.
- 2026-03-08: Customer Broadcast Banner — admin can broadcast messages to customers (above partner banner in admin panel). Displays on Shop and Home pages. Types: info/warning/success/promo. Persisted to seed_data.json.
- 2026-03-08: WooCommerce status light on admin dashboard — shows green/red indicator next to "Dashboard" heading. Polls `/api/admin/wc-status` on load. Tooltip shows which credential set is active.
- 2026-03-08: Data persistence hardened — added `customer_price_matches` to seed export/import. All 27 collections now fully persisted in `seed_data.json`.
- 2026-03-08: P0 FIX — Production checkout bug resolved. Root cause: `.env` WooCommerce API key was READ-ONLY (ck_71f...), could not create orders. Updated `.env` to use the WRITE-capable key (ck_d2a...). Added credential fallback mechanism in `create_wc_order` — if DB credentials fail, automatically retries with `.env` credentials. Added `/api/admin/wc-status` diagnostic endpoint. Refactored `woocommerce_service.py` for robustness.
- 2026-03-07: Average age shown on admin + partner dashboards. Partner feed limited to 5 entries. IP 70.126.21.249 hidden from both feeds.
- 2026-03-07: DOB logging fix v2 — track-visit backfills DOB to all older entries for same IP. Aggregation uses $filter for non-null DOB. Cross-reference note on verification screen.
- 2026-03-07: Access code toggle + DOB — admin can toggle passcode on/off from dashboard. Age verification uses DOB input. Under-21 DOBs are rejected.
- 2026-03-07: Order ban system — IP logging on every order, admin Order Bans page to ban/unban IPs, states, zip codes, names, emails.
- 2026-03-07: Site access code gate — users must enter code (default: 9876) on age verification page. Admin can change code from dashboard. Legal disclaimer (503A/503B/FDA) prominently displayed.
- 2026-03-05: Partner portal visitor stats — simplified geo stats to today-only with no numbers, added Recent Visitors feed showing location/hits/time (no IPs)
- 2026-03-05: Inventory sync — custom products added via Products page now auto-appear on Inventory page with all controls
- 2026-03-05: Promo code deletion fix — DELETE now actually removes the document instead of soft-deleting
- 2026-03-05: Product persistence fix — admin product create/update/delete now call `export_seed_data()` so custom products are saved to `seed_data.json` and survive forks/redeployments
- 2026-03-05: Default product image — new products without a custom image now use the blank vial photo with dynamically overlaid product name + dosage text matching existing label style (black bold Arial, centered below logo)
- 2026-03-05: Fixed visitor feed sorting — now sorts by `lastVisit` timestamp (not date string), most recent first. Added time display to live visitor feed.
- 2026-03-05: Fixed featured compounds sale prices on homepage — was missing pricing API fetch, now shows sale badges + strikethrough prices
- 2026-03-05: Added partner password change — new PUT /api/partners/change-password endpoint + UI in Payment tab
- 2026-03-05: Fixed partner login routing — added `/partner` (singular) route alias alongside `/partners` (plural)
