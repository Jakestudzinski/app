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

## Assets Used
- Logo: Red Pepper Labs fiery logo (provided by user)
- Banner: Test tubes with Pepper Labs branding (provided by user)

## Prioritized Backlog

### P0 - Ready for User Input
- [ ] Add real product data (names, prices, descriptions, images)
- [ ] Add real COA documents (PDF links)
- [ ] Configure WooCommerce integration links

### P1 - Future Enhancements
- [ ] Individual product detail pages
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
