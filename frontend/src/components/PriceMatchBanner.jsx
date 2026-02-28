import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Crown, ArrowRight, Zap, X, Check, Clock, Shield, Star } from 'lucide-react';
import { Button } from './ui/button';
import { Dialog, DialogContent } from './ui/dialog';

const PriceMatchInfoModal = ({ open, onClose }) => (
  <Dialog open={open} onOpenChange={onClose}>
    <DialogContent className="bg-[#0A0A0A] border border-[#FFD700]/20 max-w-[560px] p-0 rounded-none overflow-hidden [&>button]:text-white [&>button]:opacity-100 [&>button]:top-3 [&>button]:right-3 [&>button]:z-20 [&>button]:bg-[#1C1C1E] [&>button]:rounded-full [&>button]:p-1.5 [&>button]:border [&>button]:border-white/20 [&>button]:hover:bg-[#FF3B30]" data-testid="price-match-info-modal">
      <div className="h-1 bg-gradient-to-r from-[#FFD700] to-[#FF9500]" />
      <div className="p-6 overflow-y-auto max-h-[85vh]">
        <div className="flex items-center gap-2 mb-4">
          <Crown className="w-5 h-5 text-[#FFD700]" />
          <h2 className="text-lg font-black text-white">PRICE MATCH GUARANTEE</h2>
        </div>
        <p className="text-[10px] text-[#FFD700] uppercase tracking-widest mb-6">Exclusive for Gold & Platinum Reward Members</p>

        {/* How It Works */}
        <div className="mb-6">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3">How It Works</h3>
          <div className="space-y-3">
            {[
              { n: '1', title: 'Find a Lower Price', desc: 'Browse competitor websites and find the same product listed at a lower price than ours.' },
              { n: '2', title: 'Submit the URL', desc: 'Open the product on our site, use the Price Match tool, and paste the competitor\'s product URL.' },
              { n: '3', title: 'Automatic Verification', desc: 'Our system instantly scans the competitor\'s page to verify the price. If confirmed, your matched price is applied immediately.' },
              { n: '4', title: 'Manual Review (if needed)', desc: 'If auto-verification can\'t confirm the price, you can submit for manual review. Our team will verify within 24 hours and email you the result.' },
              { n: '5', title: 'Price Beaten by $1', desc: 'Once verified, we beat the competitor\'s price by $1. The new price is applied to your cart for 24 hours.' },
            ].map(step => (
              <div key={step.n} className="flex gap-3">
                <div className="w-6 h-6 bg-[#FFD700]/20 flex items-center justify-center flex-shrink-0 text-[#FFD700] font-black text-[10px]">{step.n}</div>
                <div>
                  <p className="text-xs font-bold text-white">{step.title}</p>
                  <p className="text-[11px] text-[#A1A1AA] leading-relaxed">{step.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Eligibility */}
        <div className="mb-6 bg-[#111] border border-white/5 p-4">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3 flex items-center gap-2">
            <Star className="w-3.5 h-3.5 text-[#FFD700]" /> Eligibility
          </h3>
          <ul className="space-y-2">
            {[
              'You must be a Gold (2,000+ lifetime points) or Platinum (5,000+ lifetime points) reward member.',
              'The competitor must be a legitimate peptide research supplier with a live product listing.',
              'The product must be the same compound, dosage, and form (e.g., lyophilized).',
              'The competitor\'s price must be currently visible on their product page.',
            'Gold and Platinum members may submit one price match per week.',
            ].map((item, i) => (
              <li key={i} className="flex items-start gap-2">
                <Check className="w-3.5 h-3.5 text-[#34C759] flex-shrink-0 mt-0.5" />
                <span className="text-[11px] text-[#A1A1AA]">{item}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Important Details */}
        <div className="mb-6 bg-[#111] border border-white/5 p-4">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3 flex items-center gap-2">
            <Shield className="w-3.5 h-3.5 text-[#007AFF]" /> Important Details
          </h3>
          <ul className="space-y-2">
            {[
              'Matched prices are valid for 24 hours from the time of approval.',
              'Price matches apply only to your account — they are not sitewide.',
              'Each product has a minimum threshold price. If the competitor\'s price is below our minimum, we\'ll suggest using your reward points instead.',
              'Manual review requests are processed within 24 hours. You\'ll receive an email notification with the result.',
              'We reserve the right to deny price match requests for clearance items, limited-time promotions, or prices from unauthorized sellers.',
            ].map((item, i) => (
              <li key={i} className="flex items-start gap-2">
                <span className="w-1 h-1 bg-[#52525B] rounded-full flex-shrink-0 mt-2" />
                <span className="text-[11px] text-[#A1A1AA]">{item}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* How to Become Eligible */}
        <div className="bg-[#FFD700]/5 border border-[#FFD700]/20 p-4">
          <h3 className="text-xs font-bold text-[#FFD700] uppercase tracking-wider mb-2">Not a Gold or Platinum Member Yet?</h3>
          <p className="text-[11px] text-[#A1A1AA] leading-relaxed mb-3">
            Earn reward points with every purchase and through our referral program. Once you reach Gold tier (2,000 lifetime points), the Price Match tool unlocks automatically.
          </p>
          <Link to="/shop" onClick={onClose}>
            <Button size="sm" className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none text-xs font-bold h-8">
              Start Shopping <ArrowRight className="w-3.5 h-3.5 ml-1" />
            </Button>
          </Link>
        </div>
      </div>
    </DialogContent>
  </Dialog>
);

const PriceMatchBanner = ({ variant = 'home' }) => {
  const [matchCount, setMatchCount] = useState(0);
  const [showInfo, setShowInfo] = useState(false);
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    fetch(`${API}/api/price-match/count`)
      .then(r => r.json())
      .then(d => setMatchCount(d.count || 0))
      .catch(() => {});
  }, [API]);

  if (variant === 'shop') {
    return (
      <>
        <PriceMatchInfoModal open={showInfo} onClose={() => setShowInfo(false)} />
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
            <Button
              size="sm"
              onClick={() => setShowInfo(true)}
              className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none text-xs font-bold h-8 px-4"
              data-testid="price-match-learn-more-btn"
            >
              Learn More <ArrowRight className="w-3.5 h-3.5 ml-1" />
            </Button>
          </div>
          {matchCount > 0 && (
            <p className="text-[9px] text-[#52525B] text-right mt-1 pr-1">{matchCount} price match{matchCount !== 1 ? 'es' : ''} completed on our site</p>
          )}
        </motion.div>
      </>
    );
  }

  // Home page
  return (
    <>
      <PriceMatchInfoModal open={showInfo} onClose={() => setShowInfo(false)} />
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6 }}
        className="relative overflow-hidden"
        data-testid="price-match-banner-home"
      >
        <div className="bg-[#0A0A0A] border-y border-[#FFD700]/20">
          <div className="h-[2px] bg-gradient-to-r from-transparent via-[#FFD700] to-transparent" />
          <div className="max-w-7xl mx-auto px-4 md:px-8 py-12 md:py-16">
            <div className="grid lg:grid-cols-2 gap-8 items-center">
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
                    <Button
                      variant="outline"
                      onClick={() => setShowInfo(true)}
                      className="border-[#FFD700]/30 text-[#FFD700] hover:bg-[#FFD700]/10 rounded-none px-6 h-12 text-sm font-bold"
                      data-testid="price-match-how-it-works-btn"
                    >
                      How It Works
                    </Button>
                  </div>
                  {matchCount > 0 && (
                    <p className="text-[10px] text-[#52525B]">{matchCount} price match{matchCount !== 1 ? 'es' : ''} completed on our site</p>
                  )}
                </motion.div>
              </div>
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: 0.3 }}
                className="relative"
              >
                <div className="bg-[#111] border border-[#FFD700]/20 p-6 md:p-8">
                  <div className="space-y-4">
                    {[
                      { n: '1', title: 'Find a lower price', desc: 'Spot a competitor selling the same peptide for less' },
                      { n: '2', title: 'Paste the URL', desc: 'Auto-verified instantly, or manually reviewed within 24 hours' },
                      { n: '3', title: 'We beat it by $1', desc: 'Your new price is applied instantly for 24 hours', green: true },
                    ].map(step => (
                      <div key={step.n} className="flex items-start gap-4">
                        <div className={`w-8 h-8 ${step.green ? 'bg-[#34C759]/20' : 'bg-[#FFD700]/20'} flex items-center justify-center flex-shrink-0 ${step.green ? 'text-[#34C759]' : 'text-[#FFD700]'} font-black text-sm`}>{step.n}</div>
                        <div>
                          <p className={`text-sm font-bold ${step.green ? 'text-[#34C759]' : 'text-white'}`}>{step.title}</p>
                          <p className="text-xs text-[#52525B]">{step.desc}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="mt-6 pt-4 border-t border-white/10 text-center">
                    <p className="text-xl md:text-2xl font-black text-[#FFD700]">THIS MAKES US DIFFERENT.</p>
                    <p className="text-xs text-[#52525B] mt-1">No other peptide supplier offers this</p>
                  </div>
                </div>
              </motion.div>
            </div>
          </div>
          <div className="h-[2px] bg-gradient-to-r from-transparent via-[#FFD700] to-transparent" />
        </div>
      </motion.div>
    </>
  );
};

export default PriceMatchBanner;
