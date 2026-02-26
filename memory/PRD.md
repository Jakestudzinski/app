# Red Pepper Labs - PRD

## Original Problem Statement
Build a peptide research website called "Red Pepper Labs" modeled after helivexlabs.com. Professional and trustworthy site for research peptide supplies. Must include 21+ age verification with terms agreement before entering. Hosted on Hostinger with WooCommerce for payments.

## User Personas
1. **Research Professionals** - Scientists, lab technicians, and researchers seeking high-purity peptides
2. **Industry Professionals** - Pharmaceutical and biotech professionals requiring research compounds
3. **Academic Researchers** - University researchers needing verified research materials

## Core Requirements (Static)
- 21+ age verification gate with terms agreement
- Dark theme with red/orange fiery accents
- Professional, scientific aesthetic
- Research-only disclaimers throughout
- COA (Certificates of Analysis) page
- Mobile responsive design
- Pages: Home, Shop, COA, About, Contact, Terms

## What's Been Implemented (January 2026)
- [x] Age verification modal with 21+ requirement and terms checkbox
- [x] Dark theme design with red/orange accents from fiery logo
- [x] Sticky glass-effect header with navigation
- [x] Research disclaimer banner
- [x] Home page with hero section, features, featured products, stats, FAQ
- [x] Shop page with search, category filter, sorting, grid/list view
- [x] COA page with searchable certificates table
- [x] About page with mission, values, quality promise
- [x] Contact page with form and contact info
- [x] Terms & Conditions page
- [x] Footer with disclaimers and links
- [x] Mobile responsive design
- [x] Framer Motion animations
- [x] LocalStorage for age verification persistence

## What's Been Implemented (February 2026)
- [x] 30 real products added (10 individual + 20 bulk-only)
- [x] Product detail popup modal (no separate page)
- [x] Individual pricing (single unit purchase)
- [x] Bulk pricing dropdown (10, 20, 30, 40, 50 units)
- [x] "BULK ONLY" badges for bulk-only products
- [x] Purchase type filter (All, Individual + Bulk, Bulk Only)
- [x] Missing COA request notice with support@redpep.shop
- [x] Product descriptions with research disclaimers

## Product Catalog (30 Products)
### Individual + Bulk (10 products)
- GLP-3 10mg: $60 / 10 for $400
- GLP-3 20mg: $80 / 10 for $500
- BPC-157 10mg: $40 / 10 for $300
- MOTS-C 10mg: $40 / 10 for $300
- Tesamorelin 10mg: $40 / 10 for $300
- 5-Amino-1MQ 50mg: $100 / 10 for $600
- Pinealon 10mg: $40 / 10 for $200
- BPC-157 + TB-500 10mg+10mg: $120 / 10 for $700
- GHK-Cu 100mg: $75 / 10 for $400
- Bacteriostatic Water 10ml: $10

### Bulk Only (20 products)
- GLP-1, GLP-2, TB-500, IGF, Cagrilintide, NAD+, Glow70, Klow80, AOD-9604, Ipamorelin, SS-31, DSIP, KPV, Epitalon, PT-141, Semax, Selank, Melanotan 2, Glutathione, Sermorelin

## Assets Used
- Logo: Red Pepper Labs fiery logo (provided by user)
- Banner: Test tubes with Pepper Labs branding (provided by user)
- All vials product image: Showing full product lineup

## Prioritized Backlog

### P0 - Ready for User Input
- [ ] Add real COA PDF documents (user to provide)
- [ ] Mask client names on COAs (first+last letter only)
- [ ] Configure WooCommerce integration links
- [ ] Add actual product images (crop from provided images)

### P1 - Future Enhancements
- [ ] Shopping cart functionality (if needed beyond WooCommerce)
- [ ] Newsletter signup
- [ ] Blog/Research section
- [ ] Batch number lookup tool

### P2 - Nice to Have
- [ ] Live chat support integration
- [ ] Customer testimonials section
- [ ] Affiliate/referral program
- [ ] Loyalty points system

## Technical Stack
- Frontend: React 19 with Tailwind CSS
- UI Components: Shadcn/UI
- Animations: Framer Motion
- State: LocalStorage for age verification
- Payments: WooCommerce (external on Hostinger)

## Next Tasks
1. User to provide actual product catalog (names, prices, descriptions)
2. User to provide real COA PDF documents
3. User to confirm WooCommerce product URLs for linking
4. Consider adding individual product detail pages
