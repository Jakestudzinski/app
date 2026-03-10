import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { SEOHead, BreadcrumbSchema } from '../components/SEOHead';
import { 
  FlaskConical, 
  Shield, 
  Truck, 
  FileCheck, 
  Beaker, 
  Award,
  ChevronRight,
  CheckCircle2
} from 'lucide-react';
import { Button } from '../components/ui/button';
import { ProductCard } from '../components/ProductCard';
import { ProductDetailModal } from '../components/ProductDetailModal';
import { NewsletterSignup } from '../components/NewsletterSignup';
import PriceMatchBanner from '../components/PriceMatchBanner';
import { ReviewsCarousel } from '../components/ReviewsCarousel';
import { ReferralLeaderboard } from '../components/ReferralLeaderboard';
import { WelcomeBackBanner } from '../components/WelcomeBackBanner';
import { LaunchBanner } from '../components/LaunchBanner';
import { individualProducts } from '../data/products';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '../components/ui/accordion';

// Featured products - first 4 from individual products
const featuredProducts = individualProducts.slice(0, 4).map(p => ({
  ...p,
  purchaseType: 'individual'
}));

const features = [
  {
    icon: Shield,
    title: '99%+ Purity',
    description: 'Rigorous HPLC testing ensures the highest quality research compounds.'
  },
  {
    icon: Truck,
    title: 'Fast USA Shipping',
    description: 'Orders ship within 1-2 business days. Expect delivery in 3-5 days.'
  },
  {
    icon: FileCheck,
    title: 'COA Available',
    description: 'Certificates of Analysis provided for every batch.'
  },
  {
    icon: Beaker,
    title: 'Research Grade',
    description: 'All products intended strictly for in-vitro laboratory research.'
  },
];

const faqs = [
  {
    question: 'What are the products from Red Pepper Labs intended for?',
    answer: 'All items sold by Red Pepper Labs are strictly for laboratory research use only. They are not for human or animal consumption, not for therapeutic use, and not cleared for incorporation into food, cosmetics, medical devices, or drugs.'
  },
  {
    question: 'Do you provide Certificates of Analysis (COAs)?',
    answer: 'Yes. Certificates of Analysis are available for all products. We ensure 99%+ purity through rigorous HPLC testing to provide the highest quality research peptides.'
  },
  {
    question: 'What is your shipping time?',
    answer: 'Orders are processed within 1-2 business days and shipped from the USA. You can expect delivery within 3-5 business days from receiving your tracking information.'
  },
  {
    question: 'How do I order bulk quantities?',
    answer: 'Bulk orders are available in multiples of 10 units (10, 20, 30, 40, or 50). Select bulk pricing from the product detail modal. Some products are available for bulk orders only.'
  },
];

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const HomePage = () => {
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [pricingOverrides, setPricingOverrides] = useState({});
  const [custBanner, setCustBanner] = useState(null);
  const [stockStatus, setStockStatus] = useState({});

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/pricing`)
      .then(r => r.json())
      .then(d => setPricingOverrides(d || {}))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/customer-banner`)
      .then(r => r.json())
      .then(d => { if (d && d.enabled) setCustBanner(d); })
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/stock`)
      .then(r => r.json())
      .then(d => setStockStatus(d || {}))
      .catch(() => {});
  }, []);

  const handleViewDetails = (product) => {
    setSelectedProduct(product);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedProduct(null);
  };

  const isOutOfStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object') {
      if (s.individualInStock !== undefined || s.bulkInStock !== undefined) {
        return !s.individualInStock && !s.bulkInStock;
      }
      return s.inStock === false;
    }
    return s === false;
  };

  const isLowStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object') return s.lowStock === true;
    return false;
  };

  const getVariantStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object' && (s.individualInStock !== undefined || s.bulkInStock !== undefined)) {
      return { individualInStock: s.individualInStock !== false, bulkInStock: s.bulkInStock !== false };
    }
    return null;
  };

  return (
    <div className="min-h-screen" data-testid="home-page">
      <SEOHead path="/" />
      <BreadcrumbSchema items={[{ name: 'Home', path: '/' }]} />
      {/* Launch Countdown Banner */}
      <LaunchBanner />
      {custBanner && custBanner.enabled && custBanner.message && (
        <div
          className={`border-b text-center py-3 px-4 text-sm font-medium ${
            custBanner.type === 'warning' ? 'bg-[#FF9500]/10 border-[#FF9500]/20 text-[#FF9500]' :
            custBanner.type === 'success' ? 'bg-[#34C759]/10 border-[#34C759]/20 text-[#34C759]' :
            custBanner.type === 'promo' ? 'bg-[#FFD700]/10 border-[#FFD700]/20 text-[#FFD700]' :
            'bg-[#007AFF]/10 border-[#007AFF]/20 text-[#007AFF]'
          }`}
          data-testid="customer-broadcast-banner"
        >
          {custBanner.message}
        </div>
      )}

      {/* Welcome Back Banner */}
      <WelcomeBackBanner />

      {/* Hero Section */}
      <section className="relative min-h-[90vh] flex items-center hero-gradient overflow-hidden">
        {/* Background pattern */}
        <div className="absolute inset-0 grid-pattern opacity-50" />
        
        {/* Banner image overlay */}
        <div 
          className="absolute inset-0 opacity-30"
          style={{
            backgroundImage: `url(https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/ytcg0dou_RPL%20Banner.jpg)`,
            backgroundSize: 'cover',
            backgroundPosition: 'center',
          }}
        />
        
        <div className="relative max-w-7xl mx-auto px-4 md:px-8 py-20">
          <div className="max-w-3xl">
            {/* Badge */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="inline-flex items-center gap-2 bg-[#1C1C1E] border border-white/10 px-4 py-2 mb-8"
            >
              <Award className="w-4 h-4 text-[#FF9500]" />
              <span className="text-sm text-[#A1A1AA] tracking-wide">Premium Research Peptides</span>
            </motion.div>

            {/* Headline */}
            <motion.h1
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.1 }}
              className="text-5xl md:text-7xl font-bold text-white leading-none mb-6 tracking-tight"
            >
              RESEARCH THAT{' '}
              <span className="text-[#FF3B30]">GIVES BACK.</span>
            </motion.h1>

            {/* Subtitle */}
            <motion.p
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="text-lg md:text-xl text-[#A1A1AA] mb-8 max-w-2xl leading-relaxed"
            >
              No other research supplier gives back to the community like we do — discount 
              codes, referral rewards, and a free vial contest every 90 days. Because we believe 
              research should be affordable for everyone.
            </motion.p>

            {/* CTA Buttons */}
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="flex flex-col sm:flex-row gap-4"
            >
              <Link to="/shop">
                <Button 
                  className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-14 text-base font-bold tracking-wide btn-glow"
                  data-testid="hero-shop-btn"
                >
                  <FlaskConical className="w-5 h-5 mr-2" />
                  SHOP RESEARCH PEPTIDES
                </Button>
              </Link>
              <Link to="/about">
                <Button 
                  variant="outline"
                  className="border-white/20 hover:border-white/40 text-white rounded-none px-8 h-14 text-base font-semibold"
                  data-testid="hero-about-btn"
                >
                  ABOUT OUR STANDARDS
                  <ChevronRight className="w-5 h-5 ml-2" />
                </Button>
              </Link>
            </motion.div>
          </div>
        </div>

        {/* Scroll indicator */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 0.5 }}
          className="absolute bottom-8 left-1/2 -translate-x-1/2"
        >
          <div className="w-6 h-10 border-2 border-white/20 rounded-full flex justify-center">
            <motion.div
              animate={{ y: [0, 12, 0] }}
              transition={{ duration: 1.5, repeat: Infinity }}
              className="w-1.5 h-1.5 bg-[#FF3B30] rounded-full mt-2"
            />
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-[#0A0A0A] border-y border-white/5">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                className="bg-[#050505] border border-white/5 p-6 hover:border-[#FF3B30]/30 transition-colors"
              >
                <div className="feature-icon mb-4">
                  <feature.icon className="w-6 h-6 text-[#FF3B30]" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">{feature.title}</h3>
                <p className="text-sm text-[#A1A1AA]">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Price Match Guarantee Banner */}
      <PriceMatchBanner variant="home" />

      {/* Customer Reviews */}
      <ReviewsCarousel />

      {/* Referral Leaderboard */}
      <ReferralLeaderboard />

      {/* Featured Products Section */}
      <section className="py-24 md:py-32" data-testid="featured-products">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          {/* Section header */}
          <div className="text-center mb-16">
            <motion.p
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4"
            >
              Product Catalog
            </motion.p>
            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-4xl md:text-5xl font-bold text-white mb-4"
            >
              FEATURED COMPOUNDS
            </motion.h2>
            <motion.p
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              className="text-[#A1A1AA] max-w-2xl mx-auto"
            >
              Precision-engineered research materials for laboratory study.
            </motion.p>
          </div>

          {/* Products grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {featuredProducts.map((product, index) => (
              <ProductCard 
                key={product.id} 
                product={product} 
                index={index} 
                onViewDetails={handleViewDetails}
                priceOverride={pricingOverrides[product.id]}
                outOfStock={isOutOfStock(product.id)}
                lowStock={isLowStock(product.id)}
                stockInfo={stockStatus[product.id]}
                variantStock={getVariantStock(product.id)}
              />
            ))}
          </div>

          {/* View all link */}
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-center mt-12"
          >
            <Link to="/shop">
              <Button 
                variant="outline"
                className="border-white/20 hover:border-[#FF3B30] hover:text-[#FF3B30] text-white rounded-none px-8 h-12 font-semibold"
                data-testid="view-all-products-btn"
              >
                SHOP ALL RESEARCH PEPTIDES
                <ChevronRight className="w-5 h-5 ml-2" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Product Detail Modal */}
      <ProductDetailModal 
        product={selectedProduct}
        isOpen={isModalOpen}
        onClose={handleCloseModal}
        priceOverride={selectedProduct ? pricingOverrides[selectedProduct.id] : null}
        outOfStock={selectedProduct ? isOutOfStock(selectedProduct.id) : false}
        stockInfo={selectedProduct ? stockStatus[selectedProduct.id] : null}
      />

      {/* Stats Section */}
      <section className="py-20 bg-[#0A0A0A] border-y border-white/5">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {[
              { value: '99%+', label: 'Purity Guaranteed' },
              { value: '3-5', label: 'Day Shipping' },
              { value: '30+', label: 'Research Compounds' },
              { value: '24/7', label: 'Support' },
            ].map((stat, index) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="text-center"
              >
                <p className="stat-number">{stat.value}</p>
                <p className="text-sm text-[#A1A1AA] uppercase tracking-wide">{stat.label}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Quality Section */}
      <section className="py-24 md:py-32">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            {/* Content */}
            <motion.div
              initial={{ opacity: 0, x: -30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4">
                Our Standards
              </p>
              <h2 className="text-4xl md:text-5xl font-bold text-white mb-6">
                99%+ PURE RESEARCH STANDARDS
              </h2>
              <p className="text-lg text-[#A1A1AA] mb-8 leading-relaxed">
                "Precision is not just a goal; it is our baseline protocol." At Red Pepper Labs, 
                our purpose is to deliver research peptides at fair, transparent prices. We are 
                built on a foundation of trust, integrity, and uncompromising standards.
              </p>
              <ul className="space-y-4 mb-8">
                {[
                  'HPLC testing on every batch',
                  'Lyophilized powder for maximum stability',
                  'Vacuum sealed under nitrogen',
                  'Current COAs always available',
                ].map((item, index) => (
                  <li key={index} className="flex items-center gap-3 text-[#A1A1AA]">
                    <CheckCircle2 className="w-5 h-5 text-[#34C759] flex-shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
              <Link to="/coa">
                <Button 
                  variant="outline"
                  className="border-white/20 hover:border-[#FF3B30] hover:text-[#FF3B30] text-white rounded-none px-6 h-12 font-semibold"
                >
                  VIEW CERTIFICATES
                  <ChevronRight className="w-5 h-5 ml-2" />
                </Button>
              </Link>
            </motion.div>

            {/* Image/Visual */}
            <motion.div
              initial={{ opacity: 0, x: 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              className="relative"
            >
              <div className="aspect-square bg-[#0A0A0A] border border-white/10 p-8 flex items-center justify-center">
                <img 
                  src="https://customer-assets.emergentagent.com/job_peptide-vault/artifacts/jg724kpd_all%20vials.jpg"
                  alt="Red Pepper Labs Products"
                  className="w-full h-full object-cover"
                />
              </div>
              {/* Floating stats */}
              <div className="absolute -bottom-6 -left-6 bg-[#1C1C1E] border border-white/10 p-4">
                <p className="text-3xl font-bold text-[#FF3B30]">99.2%</p>
                <p className="text-xs text-[#A1A1AA] uppercase tracking-wide">Avg. Purity</p>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="py-24 md:py-32 bg-[#0A0A0A]" data-testid="faq-section">
        <div className="max-w-3xl mx-auto px-4 md:px-8">
          <div className="text-center mb-12">
            <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4">
              Support
            </p>
            <h2 className="text-4xl md:text-5xl font-bold text-white">
              FREQUENTLY ASKED QUESTIONS
            </h2>
          </div>

          <Accordion type="single" collapsible className="space-y-4">
            {faqs.map((faq, index) => (
              <AccordionItem 
                key={index} 
                value={`item-${index}`}
                className="bg-[#050505] border border-white/10 px-6 data-[state=open]:border-[#FF3B30]/30"
              >
                <AccordionTrigger className="text-left text-white hover:text-[#FF3B30] py-5">
                  {faq.question}
                </AccordionTrigger>
                <AccordionContent className="text-[#A1A1AA] pb-5">
                  {faq.answer}
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </section>

      {/* Newsletter Section */}
      <section className="py-16 md:py-20">
        <div className="max-w-4xl mx-auto px-4 md:px-8">
          <NewsletterSignup />
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 md:py-32 relative overflow-hidden">
        <div className="absolute inset-0 hero-gradient opacity-50" />
        <div className="relative max-w-4xl mx-auto px-4 md:px-8 text-center">
          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-4xl md:text-5xl font-bold text-white mb-6"
          >
            READY TO START YOUR RESEARCH?
          </motion.h2>
          <motion.p
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-lg text-[#A1A1AA] mb-8 max-w-2xl mx-auto"
          >
            Browse our catalog of premium research peptides. All products come with 
            99%+ purity guarantee and certificates of analysis.
          </motion.p>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <Link to="/shop">
              <Button 
                className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-10 h-14 text-base font-bold tracking-wide btn-glow animate-pulse-glow"
                data-testid="cta-shop-btn"
              >
                <FlaskConical className="w-5 h-5 mr-2" />
                BROWSE CATALOG
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>
    </div>
  );
};

export default HomePage;
