import { Helmet } from 'react-helmet-async';
import { useEffect } from 'react';

const DOMAIN = 'https://redpep.shop';
const SITE_NAME = 'Red Pepper Labs';
const DEFAULT_IMAGE = 'https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg';

const SEO_DEFAULTS = {
  title: 'Red Pepper Labs | Premium Research Peptides & Compounds',
  description: 'Red Pepper Labs — your trusted source for premium research peptides. Shop BPC-157, GHK-Cu, GLP-1, Retatrutide, TB-500 & more. 99%+ purity, third-party tested, fast shipping. Biohacking starts here.',
  keywords: 'research peptides, buy peptides, BPC-157, GHK-Cu, GLP-1, retatrutide, reta, biohacking, peptide research, TB-500, MOTS-C, tesamorelin, 5-Amino-1MQ, Red Pepper Labs, peptide supplier, high purity peptides',
};

// Page-specific SEO configs
const PAGE_SEO = {
  '/': {
    title: 'Red Pepper Labs | Premium Research Peptides — BPC-157, GHK-Cu, GLP, Retatrutide',
    description: 'Red Pepper Labs is your trusted source for premium research peptides. 99%+ purity, third-party COA tested. Shop BPC-157, GHK-Cu, GLP-1, TB-500, Retatrutide & 25+ compounds. Fast shipping, bulk discounts, loyalty rewards.',
    keywords: 'research peptides, buy peptides online, peptide shop, BPC-157, GHK-Cu, GLP-1, retatrutide, biohacking, peptide supplier, Red Pepper Labs, bulk peptides, high purity peptides, peptide research chemicals',
  },
  '/shop': {
    title: 'Shop Research Peptides | BPC-157, GHK-Cu, GLP, Retatrutide & More — Red Pepper Labs',
    description: 'Browse 25+ research peptides at Red Pepper Labs. Individual vials & bulk packs of BPC-157, GHK-Cu, GLP-1, GLP-3, TB-500, Retatrutide, MOTS-C, NAD+, SS-31 & more. All 99%+ purity with COA.',
    keywords: 'buy peptides, peptide shop, BPC-157 for sale, GHK-Cu buy, GLP-1 peptide, retatrutide buy, biohacking peptides, bulk peptides, research chemicals, peptide vials, TB-500, MOTS-C, NAD+, AOD-9604, ipamorelin',
  },
  '/coa': {
    title: 'Certificates of Analysis (COA) | Third-Party Tested Peptides — Red Pepper Labs',
    description: 'View certificates of analysis for all Red Pepper Labs research peptides. Every batch is third-party tested for 99%+ purity. Transparent quality assurance for BPC-157, GHK-Cu, GLP & more.',
    keywords: 'peptide COA, certificate of analysis, third party tested peptides, peptide purity, BPC-157 COA, GHK-Cu purity, research peptide quality, lab tested peptides',
  },
  '/about': {
    title: 'About Red Pepper Labs | Trusted Peptide Research Supplier',
    description: 'Learn about Red Pepper Labs — our mission, quality standards, and commitment to the research peptide community. Premium compounds, rigorous testing, and a passion for biohacking innovation.',
    keywords: 'about Red Pepper Labs, peptide company, research peptide supplier, biohacking company, peptide quality standards, trusted peptide source',
  },
  '/contact': {
    title: 'Contact Red Pepper Labs | Peptide Research Support',
    description: 'Get in touch with Red Pepper Labs. Questions about research peptides, orders, bulk pricing, or partnerships? Our team is here to help.',
    keywords: 'contact Red Pepper Labs, peptide support, peptide questions, bulk peptide inquiry, research peptide help',
  },
  '/rewards': {
    title: 'Loyalty Rewards Program | Earn Points on Peptide Purchases — Red Pepper Labs',
    description: 'Join the Red Pepper Labs loyalty program. Earn points on every purchase, unlock exclusive tiers, and get discounts on premium research peptides like BPC-157, GHK-Cu & more.',
    keywords: 'peptide rewards, loyalty program, peptide discounts, earn points peptides, Red Pepper Labs rewards, biohacking rewards',
  },
  '/auth': {
    title: 'Sign In or Register | Red Pepper Labs',
    description: 'Create your Red Pepper Labs account to track orders, earn loyalty rewards, leave product reviews, and access exclusive peptide deals.',
    keywords: 'Red Pepper Labs login, peptide account, register peptide shop',
  },
  '/account': {
    title: 'My Account | Red Pepper Labs',
    description: 'Manage your Red Pepper Labs account — view orders, track shipments, manage addresses, check loyalty points, and leave product reviews.',
    keywords: 'peptide account, order history, loyalty points, Red Pepper Labs account',
  },
  '/cart': {
    title: 'Shopping Cart | Red Pepper Labs',
    description: 'Review your cart and proceed to checkout. Red Pepper Labs — premium research peptides with fast, secure shipping.',
    keywords: 'peptide cart, buy peptides, checkout peptides',
  },
  '/checkout': {
    title: 'Checkout | Red Pepper Labs',
    description: 'Complete your order for premium research peptides. Secure checkout with multiple payment options.',
    keywords: 'peptide checkout, buy peptides online, secure peptide order',
  },
  '/terms': {
    title: 'Terms of Service | Red Pepper Labs',
    description: 'Read the Red Pepper Labs terms of service for purchasing research peptides and using our website.',
    keywords: 'Red Pepper Labs terms, peptide terms of service',
  },
  '/privacy': {
    title: 'Privacy Policy | Red Pepper Labs',
    description: 'Red Pepper Labs privacy policy — how we protect your data when you shop for research peptides.',
    keywords: 'Red Pepper Labs privacy, peptide shop privacy policy',
  },
  '/track-order': {
    title: 'Track Your Order | Red Pepper Labs',
    description: 'Track your Red Pepper Labs peptide order in real-time. Enter your order number to see shipping status and delivery estimates.',
    keywords: 'track peptide order, peptide shipping, Red Pepper Labs order tracking',
  },
};

// Generate product-specific SEO
function getProductSEO(product) {
  if (!product) return {};
  const name = `${product.name} ${product.dosage}`;
  const price = product.singlePrice || product.bulkPrice;
  return {
    title: `${name} — Research Peptide | Red Pepper Labs`,
    description: `Buy ${name} research peptide from Red Pepper Labs. ${product.description?.slice(0, 140)}. 99%+ purity, third-party tested. From $${price}.`,
    keywords: `${product.name}, ${product.name} peptide, buy ${product.name}, ${product.name} research, ${product.dosage} ${product.name}, biohacking ${product.name}`,
  };
}

export function SEOHead({ path, product, customTitle, customDescription }) {
  const pageSeo = PAGE_SEO[path] || {};
  const productSeo = product ? getProductSEO(product) : {};

  const title = customTitle || productSeo.title || pageSeo.title || SEO_DEFAULTS.title;
  const description = customDescription || productSeo.description || pageSeo.description || SEO_DEFAULTS.description;
  const keywords = productSeo.keywords || pageSeo.keywords || SEO_DEFAULTS.keywords;
  const canonical = `${DOMAIN}${path || '/'}`;
  const image = DEFAULT_IMAGE;

  return (
    <Helmet>
      {/* Primary */}
      <title>{title}</title>
      <meta name="description" content={description} />
      <meta name="keywords" content={keywords} />
      <link rel="canonical" href={canonical} />

      {/* Open Graph */}
      <meta property="og:type" content="website" />
      <meta property="og:site_name" content={SITE_NAME} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:url" content={canonical} />
      <meta property="og:image" content={image} />
      <meta property="og:locale" content="en_US" />

      {/* Twitter */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={title} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={image} />
    </Helmet>
  );
}

// Helper to inject JSON-LD into document head
function useJsonLd(id, schema) {
  useEffect(() => {
    if (!schema) return;
    const existing = document.getElementById(id);
    if (existing) existing.remove();
    const script = document.createElement('script');
    script.id = id;
    script.type = 'application/ld+json';
    script.textContent = JSON.stringify(schema);
    document.head.appendChild(script);
    return () => { const el = document.getElementById(id); if (el) el.remove(); };
  }, [id, schema]);
}

// JSON-LD Organization schema
export function OrganizationSchema() {
  useJsonLd('ld-organization', {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: SITE_NAME,
    url: DOMAIN,
    logo: DEFAULT_IMAGE,
    description: SEO_DEFAULTS.description,
    sameAs: [],
    contactPoint: {
      '@type': 'ContactPoint',
      contactType: 'customer service',
      url: `${DOMAIN}/contact`,
    },
  });
  return null;
}

// JSON-LD WebSite schema with SearchAction
export function WebSiteSchema() {
  useJsonLd('ld-website', {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    name: SITE_NAME,
    url: DOMAIN,
    potentialAction: {
      '@type': 'SearchAction',
      target: `${DOMAIN}/shop?q={search_term_string}`,
      'query-input': 'required name=search_term_string',
    },
  });
  return null;
}

// JSON-LD Product schema
export function ProductSchema({ product, rating }) {
  const price = product?.singlePrice || product?.bulkPrice;
  const schema = product ? {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: `${product.name} ${product.dosage}`,
    description: product.description,
    brand: { '@type': 'Brand', name: SITE_NAME },
    url: `${DOMAIN}/shop`,
    image: DEFAULT_IMAGE,
    offers: {
      '@type': 'Offer',
      price: price,
      priceCurrency: 'USD',
      availability: 'https://schema.org/InStock',
      seller: { '@type': 'Organization', name: SITE_NAME },
    },
    ...(rating && rating.count > 0 ? {
      aggregateRating: {
        '@type': 'AggregateRating',
        ratingValue: rating.avg,
        reviewCount: rating.count,
        bestRating: 5,
        worstRating: 1,
      },
    } : {}),
  } : null;
  useJsonLd('ld-product', schema);
  return null;
}

// JSON-LD BreadcrumbList
export function BreadcrumbSchema({ items }) {
  const schema = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      item: `${DOMAIN}${item.path}`,
    })),
  };
  useJsonLd('ld-breadcrumb', schema);
  return null;
}

// JSON-LD ItemList for the shop page (all products)
export function ProductListSchema({ products }) {
  const schema = products?.length ? {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    itemListElement: products.slice(0, 30).map((p, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      item: {
        '@type': 'Product',
        name: `${p.name} ${p.dosage}`,
        description: p.description?.slice(0, 160),
        offers: {
          '@type': 'Offer',
          price: p.singlePrice || p.bulkPrice,
          priceCurrency: 'USD',
        },
      },
    })),
  } : null;
  useJsonLd('ld-productlist', schema);
  return null;
}
