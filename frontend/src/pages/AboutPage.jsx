import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  Shield, 
  FlaskConical, 
  Award, 
  Users, 
  CheckCircle2, 
  ChevronRight,
  Microscope,
  Target,
  Zap,
  Tag
} from 'lucide-react';
import { Button } from '../components/ui/button';
import { SEOHead, BreadcrumbSchema } from '../components/SEOHead';
import { individualProducts } from '../data/products';
import ProductImage from '../components/ProductImage';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const values = [
  {
    icon: Shield,
    title: 'Integrity',
    description: 'We maintain the highest ethical standards in all our operations, ensuring transparency in sourcing, testing, and delivery.'
  },
  {
    icon: Target,
    title: 'Precision',
    description: 'Every compound undergoes rigorous quality control. 99%+ purity is not a goal—it\'s our baseline standard.'
  },
  {
    icon: Zap,
    title: 'Reliability',
    description: 'Consistent quality, fast shipping, and responsive support. We\'re here when you need us.'
  },
];

const milestones = [
  { value: '99%+', label: 'Purity Standard' },
  { value: '100%', label: 'COA Availability' },
  { value: '3-5', label: 'Day Delivery' },
  { value: '24/7', label: 'Support' },
];

export const AboutPage = () => {
  const [pricingOverrides, setPricingOverrides] = useState({});
  const featuredCompounds = individualProducts.slice(0, 6);

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/pricing`)
      .then(r => r.json())
      .then(d => setPricingOverrides(d || {}))
      .catch(() => {});
  }, []);

  return (
    <div className="min-h-screen" data-testid="about-page">
      <SEOHead path="/about" />
      <BreadcrumbSchema items={[{ name: 'Home', path: '/' }, { name: 'About', path: '/about' }]} />
      {/* Hero Section */}
      <section className="py-20 md:py-32 relative overflow-hidden">
        <div className="absolute inset-0 hero-gradient opacity-50" />
        <div className="relative max-w-7xl mx-auto px-4 md:px-8">
          <div className="max-w-3xl">
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4"
            >
              About Us
            </motion.p>
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-4xl md:text-6xl font-bold text-white mb-6 leading-tight"
            >
              SETTING THE STANDARD FOR{' '}
              <span className="text-[#FF3B30]">RESEARCH EXCELLENCE</span>
            </motion.h1>
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-lg text-[#A1A1AA] leading-relaxed"
            >
              Red Pepper Labs was founded with a singular mission: to provide the scientific 
              community with research-grade peptides and compounds of uncompromising quality. 
              We believe that precision in research starts with precision in materials.
            </motion.p>
          </div>
        </div>
      </section>

      {/* Mission Section */}
      <section className="py-20 bg-[#0A0A0A] border-y border-white/5">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <motion.div
              initial={{ opacity: 0, x: -30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <div className="aspect-square bg-[#050505] border border-white/10 p-8 flex items-center justify-center relative">
                <img 
                  src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
                  alt="Red Pepper Labs Logo"
                  className="w-64 h-64 object-contain"
                />
                {/* Decorative corner */}
                <div className="absolute top-0 right-0 w-20 h-20 border-t-2 border-r-2 border-[#FF3B30]" />
                <div className="absolute bottom-0 left-0 w-20 h-20 border-b-2 border-l-2 border-[#FF3B30]" />
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, x: 30 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
            >
              <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4">
                Our Mission
              </p>
              <h2 className="text-3xl md:text-4xl font-bold text-white mb-6">
                PRECISION IS NOT JUST A GOAL — IT IS OUR BASELINE PROTOCOL
              </h2>
              <p className="text-[#A1A1AA] mb-6 leading-relaxed">
                At Red Pepper Labs, our purpose is to deliver research peptides at fair, 
                transparent prices. We are built on a foundation of trust, integrity, and 
                uncompromising standards.
              </p>
              <p className="text-[#A1A1AA] mb-8 leading-relaxed">
                Every product we offer undergoes rigorous testing to ensure 
                99%+ purity. We provide complete transparency through batch-specific 
                Certificates of Analysis, giving researchers the confidence they need 
                to pursue groundbreaking work.
              </p>
              <ul className="space-y-3">
                {[
                  'Testing on every batch',
                  'Transparent pricing with no hidden fees',
                  'Fast, reliable shipping from the USA',
                  'Responsive customer support',
                ].map((item, index) => (
                  <li key={index} className="flex items-center gap-3 text-[#A1A1AA]">
                    <CheckCircle2 className="w-5 h-5 text-[#34C759] flex-shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="py-16">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {milestones.map((stat, index) => (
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

      {/* Values Section */}
      <section className="py-20 bg-[#0A0A0A] border-y border-white/5">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="text-center mb-16">
            <motion.p
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4"
            >
              Our Values
            </motion.p>
            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-3xl md:text-4xl font-bold text-white"
            >
              WHAT DRIVES US
            </motion.h2>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {values.map((value, index) => (
              <motion.div
                key={value.title}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="bg-[#050505] border border-white/10 p-8 hover:border-[#FF3B30]/30 transition-colors"
              >
                <div className="feature-icon mb-6">
                  <value.icon className="w-6 h-6 text-[#FF3B30]" />
                </div>
                <h3 className="text-xl font-bold text-white mb-3">{value.title}</h3>
                <p className="text-[#A1A1AA] leading-relaxed">{value.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Quality Promise Section */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="bg-[#0A0A0A] border border-white/10 p-8 md:p-12">
            <div className="grid md:grid-cols-2 gap-12 items-center">
              <div>
                <Award className="w-12 h-12 text-[#FF9500] mb-6" />
                <h2 className="text-3xl font-bold text-white mb-4">
                  Our Quality Promise
                </h2>
                <p className="text-[#A1A1AA] mb-6 leading-relaxed">
                  Every compound that leaves our facility has been verified for purity, 
                  stability, and consistency. We don't just meet industry standards — 
                  we exceed them.
                </p>
                <ul className="space-y-4">
                  <li className="flex items-start gap-3">
                    <div className="w-6 h-6 bg-[#FF3B30]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <span className="text-[#FF3B30] text-sm font-bold">1</span>
                    </div>
                    <div>
                      <p className="text-white font-semibold">HPLC Analysis</p>
                      <p className="text-sm text-[#A1A1AA]">High-Performance Liquid Chromatography for accurate purity verification</p>
                    </div>
                  </li>
                  <li className="flex items-start gap-3">
                    <div className="w-6 h-6 bg-[#FF3B30]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <span className="text-[#FF3B30] text-sm font-bold">2</span>
                    </div>
                    <div>
                      <p className="text-white font-semibold">Mass Spectrometry</p>
                      <p className="text-sm text-[#A1A1AA]">Molecular weight confirmation to ensure compound identity</p>
                    </div>
                  </li>
                  <li className="flex items-start gap-3">
                    <div className="w-6 h-6 bg-[#FF3B30]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <span className="text-[#FF3B30] text-sm font-bold">3</span>
                    </div>
                    <div>
                      <p className="text-white font-semibold">Vendor Verification</p>
                      <p className="text-sm text-[#A1A1AA]">Vendor-provided COAs for quality assurance</p>
                    </div>
                  </li>
                </ul>
              </div>
              <div className="flex justify-center">
                <div className="relative">
                  <Microscope className="w-48 h-48 text-[#FF3B30]/20" />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <div className="text-center">
                      <p className="text-5xl font-bold text-[#FF3B30]">99%+</p>
                      <p className="text-sm text-[#A1A1AA] uppercase tracking-wide">Purity</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Featured Compounds with Sale Prices */}
      <section className="py-20" data-testid="featured-compounds-section">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="text-center mb-12">
            <motion.p
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              className="text-sm text-[#FF3B30] uppercase tracking-widest mb-4"
            >
              Featured Compounds
            </motion.p>
            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-3xl md:text-4xl font-bold text-white"
            >
              RESEARCH-GRADE PEPTIDES
            </motion.h2>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {featuredCompounds.map((product, index) => {
              const override = pricingOverrides[product.id];
              const onSale = override?.onSale;
              const salePrice = override?.singlePrice;
              const hasSalePrice = onSale && salePrice != null && salePrice < product.singlePrice;

              return (
                <motion.div
                  key={product.id}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.05 }}
                  className="bg-[#0A0A0A] border border-white/5 hover:border-[#FF3B30]/30 transition-all p-4 group"
                  data-testid={`featured-compound-${product.id}`}
                >
                  <div className="aspect-square mb-3 overflow-hidden relative">
                    <ProductImage productId={product.id} product={product} alt={product.name} />
                    {hasSalePrice && (
                      <div className="absolute top-1 right-1 bg-[#FFD700] px-1.5 py-0.5">
                        <span className="text-[9px] font-black text-black">SALE</span>
                      </div>
                    )}
                  </div>
                  <p className="text-xs font-bold text-white group-hover:text-[#FF3B30] transition-colors truncate">{product.name}</p>
                  <p className="text-[10px] text-[#52525B] mb-2">{product.dosage}</p>
                  <div className="flex items-center gap-1.5">
                    {hasSalePrice ? (
                      <>
                        <span className="text-[10px] text-[#52525B] line-through">${product.singlePrice}</span>
                        <span className="text-sm font-black text-[#FF3B30]">${salePrice}</span>
                      </>
                    ) : (
                      <span className="text-sm font-black text-white">${override?.singlePrice ?? product.singlePrice}</span>
                    )}
                  </div>
                </motion.div>
              );
            })}
          </div>

          <div className="text-center mt-8">
            <Link to="/shop">
              <Button className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-10 font-bold text-sm" data-testid="about-view-all-btn">
                <FlaskConical className="w-4 h-4 mr-2" /> View All Products
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-[#0A0A0A]">
        <div className="max-w-4xl mx-auto px-4 md:px-8 text-center">
          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-3xl md:text-4xl font-bold text-white mb-6"
          >
            READY TO EXPLORE OUR CATALOG?
          </motion.h2>
          <motion.p
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            className="text-[#A1A1AA] mb-8"
          >
            Browse our selection of premium research peptides and compounds.
          </motion.p>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="flex flex-col sm:flex-row gap-4 justify-center"
          >
            <Link to="/shop">
              <Button 
                className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-12 font-bold btn-glow"
                data-testid="about-shop-btn"
              >
                <FlaskConical className="w-5 h-5 mr-2" />
                VIEW PRODUCTS
              </Button>
            </Link>
            <Link to="/contact">
              <Button 
                variant="outline"
                className="border-white/20 hover:border-[#FF3B30] text-white rounded-none px-8 h-12 font-semibold"
                data-testid="about-contact-btn"
              >
                CONTACT US
                <ChevronRight className="w-5 h-5 ml-2" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>
    </div>
  );
};

export default AboutPage;
