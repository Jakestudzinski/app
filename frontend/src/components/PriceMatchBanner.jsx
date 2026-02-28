import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Crown, ArrowRight, Zap } from 'lucide-react';
import { Button } from './ui/button';

const PriceMatchBanner = ({ variant = 'home' }) => {
  const [matchCount, setMatchCount] = useState(0);
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    fetch(`${API}/api/price-match/count`)
      .then(r => r.json())
      .then(d => setMatchCount(d.count || 0))
      .catch(() => {});
  }, [API]);

  if (variant === 'shop') {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        className="mb-8 relative overflow-hidden"
        data-testid="price-match-banner-shop"
      >
        <div className="bg-gradient-to-r from-[#FFD700]/10 via-[#FF9500]/10 to-[#FFD700]/10 border border-[#FFD700]/30 p-4 flex items-center justify-between gap-4 flex-wrap">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-[#FFD700]/20 flex items-center justify-center flex-shrink-0">
              <Crown className="w-5 h-5 text-[#FFD700]" />
            </div>
            <div>
              <p className="text-sm font-bold text-[#FFD700]">
                PRICE MATCH GUARANTEE
                <span className="text-[10px] text-[#A1A1AA] font-normal ml-2">Gold & Platinum Members</span>
              </p>
              <p className="text-xs text-[#A1A1AA]">
                Found it cheaper? We'll beat any competitor's price by $1. <strong className="text-white">This makes us different.</strong>
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/account">
              <Button size="sm" className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none text-xs font-bold h-8 px-4">
                Learn More <ArrowRight className="w-3.5 h-3.5 ml-1" />
              </Button>
            </Link>
          </div>
        </div>
        {matchCount > 0 && (
          <p className="text-[9px] text-[#52525B] text-right mt-1 pr-1">{matchCount} price match{matchCount !== 1 ? 'es' : ''} completed on our site</p>
        )}
      </motion.div>
    );
  }

  // Home page - big and prominent
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.6 }}
      className="relative overflow-hidden"
      data-testid="price-match-banner-home"
    >
      <div className="bg-[#0A0A0A] border-y border-[#FFD700]/20">
        {/* Gold shimmer top */}
        <div className="h-[2px] bg-gradient-to-r from-transparent via-[#FFD700] to-transparent" />

        <div className="max-w-7xl mx-auto px-4 md:px-8 py-12 md:py-16">
          <div className="grid lg:grid-cols-2 gap-8 items-center">
            {/* Left - Content */}
            <div>
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.2 }}
              >
                <div className="inline-flex items-center gap-2 bg-[#FFD700]/10 border border-[#FFD700]/30 px-3 py-1.5 mb-4">
                  <Crown className="w-4 h-4 text-[#FFD700]" />
                  <span className="text-[10px] font-bold text-[#FFD700] uppercase tracking-widest">Gold & Platinum Exclusive</span>
                </div>

                <h2 className="text-3xl md:text-4xl lg:text-5xl font-black text-white mb-4 leading-tight">
                  PRICE MATCH{' '}
                  <span className="text-[#FFD700]">GUARANTEE</span>
                </h2>

                <p className="text-base md:text-lg text-[#A1A1AA] mb-6 max-w-lg leading-relaxed">
                  Found a competitor with a lower price? Paste their URL and we'll
                  <strong className="text-white"> beat it by $1</strong> — automatically verified or manually reviewed within 24 hours.
                </p>

                <div className="flex flex-col sm:flex-row gap-3 mb-4">
                  <Link to="/shop">
                    <Button className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none px-6 h-12 text-sm font-black tracking-wide">
                      <Zap className="w-4 h-4 mr-2" />
                      TRY PRICE MATCH NOW
                    </Button>
                  </Link>
                </div>
                {matchCount > 0 && (
                  <p className="text-[10px] text-[#52525B]">{matchCount} price match{matchCount !== 1 ? 'es' : ''} completed on our site</p>
                )}
              </motion.div>
            </div>

            {/* Right - Visual */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.3 }}
              className="relative"
            >
              <div className="bg-[#111] border border-[#FFD700]/20 p-6 md:p-8">
                <div className="space-y-4">
                  {/* Step 1 */}
                  <div className="flex items-start gap-4">
                    <div className="w-8 h-8 bg-[#FFD700]/20 flex items-center justify-center flex-shrink-0 text-[#FFD700] font-black text-sm">1</div>
                    <div>
                      <p className="text-sm font-bold text-white">Find a lower price</p>
                      <p className="text-xs text-[#52525B]">Spot a competitor selling the same peptide for less</p>
                    </div>
                  </div>
                  {/* Step 2 */}
                  <div className="flex items-start gap-4">
                    <div className="w-8 h-8 bg-[#FFD700]/20 flex items-center justify-center flex-shrink-0 text-[#FFD700] font-black text-sm">2</div>
                    <div>
                      <p className="text-sm font-bold text-white">Paste the URL</p>
                      <p className="text-xs text-[#52525B]">Auto-verified instantly, or manually reviewed within 24 hours</p>
                    </div>
                  </div>
                  {/* Step 3 */}
                  <div className="flex items-start gap-4">
                    <div className="w-8 h-8 bg-[#34C759]/20 flex items-center justify-center flex-shrink-0 text-[#34C759] font-black text-sm">3</div>
                    <div>
                      <p className="text-sm font-bold text-[#34C759]">We beat it by $1</p>
                      <p className="text-xs text-[#52525B]">Your new price is applied instantly for 24 hours</p>
                    </div>
                  </div>
                </div>

                {/* Emphasis */}
                <div className="mt-6 pt-4 border-t border-white/10 text-center">
                  <p className="text-xl md:text-2xl font-black text-[#FFD700]">THIS MAKES US DIFFERENT.</p>
                  <p className="text-xs text-[#52525B] mt-1">No other peptide supplier offers this</p>
                </div>
              </div>
            </motion.div>
          </div>
        </div>

        {/* Gold shimmer bottom */}
        <div className="h-[2px] bg-gradient-to-r from-transparent via-[#FFD700] to-transparent" />
      </div>
    </motion.div>
  );
};

export default PriceMatchBanner;
