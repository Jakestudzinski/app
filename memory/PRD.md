# Red Pepper Labs - PRD

## Original Problem Statement
Build a professional, trustworthy peptide research supply website named "Red Pepper Labs," modeled after helivexlabs.com. Full e-commerce platform with WooCommerce integration, admin panel, partner/affiliate program, customer loyalty system, and comprehensive SEO.

## Core Architecture
- **Frontend**: React (CRA) + Tailwind + Shadcn/UI + Framer Motion
- **Backend**: FastAPI + MongoDB (Motor async)
- **Payments**: WooCommerce REST API (checkout + refunds)
- **Email**: SMTP (Hostinger)
- **Domain**: redpep.shop

## What's Been Implemented

### E-Commerce
- Product catalog with individual & bulk pricing
- WooCommerce checkout integration
- Per-variant inventory control (individual/bulk stock)
- Promo codes (percentage & fixed dollar), loyalty points (lifetime-based tiers)
- Order tracking & management
- Partner commissions deferred to payment confirmation

### Admin Panel (/admin)
- Dashboard with KPIs, WooCommerce Payments Overview (Net Balance, Collected, Refunded, Pending)
- Orders, customers, products, pricing, per-variant inventory, partner/affiliate management
- Promo codes, review moderation, referral tracking, loyalty settings
- SEO dashboard, WooCommerce refund processing with email notifications
- Price match system, email blast, abandoned cart tracking

### Partner Portal (/partners)
- Individual referral URL at top, commission tracking (paid orders only)
- $15 fixed promo discount display, visible logout button
- Social media tips (TikTok @pepelabs)

### Customer-Facing
- Age verification, Shop page with LaunchBanner + fire sale text
- Product detail modals, reviews with verified purchase badges
- OOS: Add to Cart disabled per variant stock
- About page with Featured Compounds + sale prices
- **Referral program**: Sign in → generate URL → 90-day contest ($200 reward points)
- COA page: vendor COAs (no download), vendor COA notice
- Rewards page, order lookup, contact form

### Social Media
- Twitter/X (@redpeplabs) and TikTok (@pepelabs) icons in header

### SEO
- Dynamic meta tags, JSON-LD schemas, sitemap, robots.txt
- No "third-party testing" claims in SEO meta

### Cart & Checkout
- "Please allow up to 2 days for processing" on all cart/checkout views

## Key Credentials
- **Admin**: admin / Peptiderichgang
- **Partner**: testinfluencer / test123

## Changes This Session
1. Removed "third-party testing" language from entire site (home, COA, about, SEO meta)
2. COA page: no download, vendor COA notice, "Vendor Verified" card
3. Processing notice on CartPage, CartSlideout, CheckoutPage
4. Removed 33% referral discount, replaced with URL-based 90-day contest
5. TikTok @pepelabs, Twitter @redpeplabs icons in header
6. LaunchBanner on shop page with fire sale text
7. Refund email notifications, WooCommerce balance overview
8. OOS add-to-cart disabled, partner URL banner, $15 promo display
9. Partner commissions only on paid orders, order completion on webhook

## NOT Doing (per user)
- Batch Number Lookup Tool, Centralize Product Data, Blog/research section
