# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies. Must include 21+ age verification with terms agreement before entering. Uses WooCommerce for payment processing (external redirect to redpep.shop).

## User Personas
1. **Research Professionals** - Scientists, lab technicians, and researchers seeking high-purity peptides
2. **Industry Professionals** - Pharmaceutical and biotech professionals requiring research compounds
3. **Academic Researchers** - University researchers needing verified research materials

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
- Product detail popup modal
- Individual and bulk pricing
- Full shopping cart with CartContext (localStorage persistence)
- Cart slideout, cart page, checkout page
- Order creation API (saved to MongoDB)
- Redirect to WooCommerce for payment
- Newsletter signup (frontend + backend API)
- 18 verified COAs with masked client names

### Phase 3 - Polish & Fixes (February 2026)
- Individual product images via CSS sprite sheet technique (background-position cropping from composite vial grid)
- COA client names pre-masked in data (L**********e, b***k, J**********n)
- Support email corrected to support@redpep.shop across all pages (Terms, Contact, COA, Footer)
- Fixed age verification dropdown z-index (was hidden behind modal overlay)
- Added Related Products section in product detail modal (4 same-category products, clickable to switch)
- Added Recently Viewed section on Shop page (tracks viewed products in localStorage, persists across sessions)

## Product Catalog (30 Products)
### Individual + Bulk (10 products)
- GLP-3 10mg, GLP-3 20mg, BPC-157 10mg, MOTS-C 10mg, Tesamorelin 10mg
- 5-Amino-1MQ 50mg, Pinealon 10mg, BPC-157+TB-500 combo, GHK-Cu 100mg, Bac Water 10ml

### Bulk Only (20 products)
- GLP-1, GLP-2, TB-500, IGF, Cagrilintide, NAD+, Glow70, Klow80, AOD-9604
- Ipamorelin, SS-31, DSIP, KPV, Epitalon, PT-141, Semax, Selank, Melanotan 2, Glutathione, Sermorelin

## Technical Stack
- Frontend: React 19, Tailwind CSS, Shadcn/UI, Framer Motion
- Backend: FastAPI (Python)
- Database: MongoDB
- State: React Context (cart), localStorage (age verification, cart persistence)
- Payment: External WooCommerce redirect (redpep.shop)
- Images: CSS sprite sheet technique for product vials

## Prioritized Backlog

### P1 - Potential Enhancements
- Blog/Research section
- Batch number lookup tool
- Live chat support integration

### P2 - Nice to Have
- Customer testimonials section
- Affiliate/referral program
- Loyalty points system
