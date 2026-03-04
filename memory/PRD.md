# Red Pepper Labs - PRD

## Original Problem Statement
Build a professional, trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full e-commerce platform with WooCommerce integration, admin panel, partner/affiliate program, customer loyalty system, and comprehensive SEO.

## Core Architecture
- **Frontend**: React (CRA) + Tailwind + Shadcn/UI + Framer Motion
- **Backend**: FastAPI + MongoDB (Motor async)
- **Payments**: WooCommerce REST API (checkout + refunds)
- **Email**: SMTP (Hostinger) for order confirmations, refund notifications, tracking, referral emails
- **Domain**: redpep.shop

## What's Been Implemented

### E-Commerce
- Product catalog with individual & bulk pricing
- WooCommerce checkout integration
- Per-variant inventory control (individual/bulk stock)
- Promo codes (percentage & fixed dollar)
- Loyalty points system with tiered rewards (lifetime-based, never drops)
- Order tracking & management

### Admin Panel (/admin)
- Dashboard with KPI cards, revenue breakdown, recent orders
- WooCommerce Payments Overview (Net Balance, Collected, Refunded, Pending)
- Orders management with status/payment updates
- Customer management & analytics
- Product management with pricing overrides (sale prices, floor prices)
- Per-variant inventory management
- Partner/affiliate management
- Promo code management
- Review moderation
- Referral tracking + admin can award reward points to contest winners via Loyalty panel
- Loyalty settings configuration
- SEO dashboard (keywords, sitemap, robots.txt)
- Direct WooCommerce refund processing with email notifications
- Price match guarantee system (web scraping)
- Email blast tool
- Abandoned cart tracking

### Partner Portal (/partners)
- Partner login & dashboard
- Individual referral URL prominently displayed at top
- Commission tracking (daily/monthly/period) - only on paid orders
- Click tracking, payment history, buyer analytics
- Visible logout button, correct promo discount display ($15 fixed)
- Social media marketing tips (updated TikTok @pepelabs)

### Customer-Facing
- Age verification gate (21+)
- Shop page with LaunchBanner, filtering, stock status, sale badges, fire sale text
- Product detail modals with reviews & ratings, verified purchase badges
- OOS products: Add to Cart disabled per variant stock
- About page with Featured Compounds section + sale prices
- Rewards/loyalty page with tier progression
- **Referral system**: Sign in → generate unique URL → share → purchases count toward 90-day contest ($200 reward points prize)
- Order lookup, contact form

### Social Media Integration
- **Twitter/X**: @redpeplabs - icon in header top-right
- **TikTok**: @pepelabs - icon in header top-right
- Both link to respective accounts

### SEO
- Dynamic meta tags, Open Graph, canonical URLs
- JSON-LD schemas, Sitemap.xml & robots.txt, Google Search Console verification
- Admin SEO keyword management

### Technical Features
- Partner commissions deferred to payment confirmation
- Data seeding on startup for persistence across deployments
- Webhook-based order completion: WC payment -> status "completed" + paymentStatus "paid"
- LaunchBanner on both Home and Shop pages with fire sale text

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / test123

## Changes Made This Session
1. Removed 33% referral discount from all pages (frontend + backend)
2. Removed "submit your post for 33% off" claim form
3. Referral program now: sign in -> generate URL -> share -> purchases enter 90-day contest
4. TikTok @redpepshop -> @pepelabs everywhere
5. Added Twitter (@redpeplabs) and TikTok (@pepelabs) icons to header top-right
6. LaunchBanner added to Shop page
7. Fire sale text added to LaunchBanner (shows after launch date)
8. Backend leaderboard now uses referrals collection (not social_referral_claims)
9. Referral emails updated (no 33%, updated handles)

## NOT Doing (per user request)
- Batch Number Lookup Tool
- Centralize Product Data (productData.js refactor)
- Additional refactoring

## Backlog
- Blog/research section (deferred by user)
