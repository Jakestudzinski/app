import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { Crown, Gift, Star, Users, Zap, Trophy, ArrowRight, Check, Mail, ShoppingCart, TrendingUp, Shield } from 'lucide-react';
import { Button } from '../components/ui/button';
import { SEOHead, BreadcrumbSchema } from '../components/SEOHead';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const DEFAULT_TIERS = [
  { name: 'Bronze', minPoints: 0, multiplier: 1.0, color: '#CD7F32', perks: ['Earn 1 point per $1 spent', 'Access to member-only promos'] },
  { name: 'Silver', minPoints: 500, multiplier: 1.25, color: '#C0C0C0', perks: ['1.25x point multiplier on all purchases', 'All Bronze perks'] },
  { name: 'Gold', minPoints: 2000, multiplier: 1.5, color: '#FFD700', perks: ['1.5x point multiplier on all purchases', 'Price Match Guarantee access', 'Priority customer support', 'All Silver perks'] },
  { name: 'Platinum', minPoints: 5000, multiplier: 2.0, color: '#E5E4E2', perks: ['2x point multiplier on all purchases', 'Price Match Guarantee access', 'Expedited packaging', 'Exclusive Platinum-only offers', 'All Gold perks'] },
];

const Section = ({ icon: Icon, iconColor, title, children, delay = 0 }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    whileInView={{ opacity: 1, y: 0 }}
    viewport={{ once: true }}
    transition={{ delay }}
    className="bg-[#0A0A0A] border border-white/5 p-6 md:p-8"
  >
    <div className="flex items-center gap-3 mb-5">
      <div className="w-10 h-10 flex items-center justify-center" style={{ backgroundColor: `${iconColor}20` }}>
        <Icon className="w-5 h-5" style={{ color: iconColor }} />
      </div>
      <h2 className="text-base md:text-lg font-black text-white uppercase tracking-wide">{title}</h2>
    </div>
    {children}
  </motion.div>
);

export const RewardsPage = () => {
  const [tiers, setTiers] = useState(DEFAULT_TIERS);
  const [settings, setSettings] = useState({ pointsPerDollar: 1, redemptionRate: 100, minRedemption: 100 });

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/loyalty/tiers`)
      .then(r => r.json())
      .then(data => {
        if (data.tiers?.length) setTiers(data.tiers);
        setSettings({ pointsPerDollar: data.pointsPerDollar || 1, redemptionRate: data.redemptionRate || 100, minRedemption: data.minRedemption || 100 });
      })
      .catch(() => {});
  }, []);

  const formatMin = (val) => typeof val === 'number' ? val.toLocaleString() : val;

  return (
    <div className="min-h-screen py-12" data-testid="rewards-page">
      <SEOHead path="/rewards" />
      <BreadcrumbSchema items={[{ name: 'Home', path: '/' }, { name: 'Rewards', path: '/rewards' }]} />
      <div className="max-w-4xl mx-auto px-4 md:px-8">
        {/* Hero */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="mb-12 text-center">
          <div className="inline-flex items-center gap-2 bg-[#FFD700]/10 border border-[#FFD700]/30 px-4 py-2 mb-4">
            <Crown className="w-4 h-4 text-[#FFD700]" />
            <span className="text-[10px] font-bold text-[#FFD700] uppercase tracking-widest">Red Pepper Labs</span>
          </div>
          <h1 className="text-4xl md:text-5xl font-black text-white mb-4">
            REWARDS <span className="text-[#FF3B30]">PROGRAM</span>
          </h1>
          <p className="text-[#A1A1AA] max-w-xl mx-auto">
            Every purchase earns you points. Every point brings you closer to exclusive perks, discounts, and our industry-first Price Match Guarantee.
          </p>
        </motion.div>

        <div className="space-y-6">
          {/* How You Earn */}
          <Section icon={Zap} iconColor="#FF3B30" title="How You Earn Points" delay={0.1}>
            <div className="space-y-4">
              <div className="flex items-start gap-4 p-4 bg-[#111] border border-white/5">
                <ShoppingCart className="w-5 h-5 text-[#FF3B30] flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-bold text-white">Every Purchase</p>
                  <p className="text-xs text-[#A1A1AA] mb-3">Earn <strong className="text-white">{settings.pointsPerDollar} point{settings.pointsPerDollar !== 1 ? 's' : ''} for every $1 spent</strong>. Your tier multiplier boosts this further!</p>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                    {tiers.map(tier => {
                      const ptsPerDollar = settings.pointsPerDollar * tier.multiplier;
                      const dollarValue = (ptsPerDollar / settings.redemptionRate).toFixed(2);
                      const per100 = (100 * ptsPerDollar / settings.redemptionRate).toFixed(2);
                      return (
                        <div key={tier.name} className="bg-[#0A0A0A] border border-white/5 p-2 text-center" style={{ borderColor: `${tier.color}30` }}>
                          <p className="text-[10px] font-bold" style={{ color: tier.color }}>{tier.name}</p>
                          <p className="text-sm font-black text-white">{tier.multiplier}x</p>
                          <p className="text-[10px] text-[#A1A1AA]">{ptsPerDollar} pts/$1</p>
                          <p className="text-[10px] font-bold" style={{ color: tier.color }}>${per100} back per $100</p>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
              <div className="flex items-start gap-4 p-4 bg-[#34C759]/5 border border-[#34C759]/20">
                <Mail className="w-5 h-5 text-[#34C759] flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-bold text-white">Newsletter Signup</p>
                  <p className="text-xs text-[#A1A1AA]">Sign up for our email list and receive <strong className="text-[#34C759]">300 FREE bonus points</strong> instantly added to your account. That's free money toward your next order!</p>
                </div>
              </div>
              <div className="flex items-start gap-4 p-4 bg-[#007AFF]/5 border border-[#007AFF]/20">
                <Users className="w-5 h-5 text-[#007AFF] flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm font-bold text-white">Refer a Friend</p>
                  <p className="text-xs text-[#A1A1AA]">Share your unique referral link. When your friend makes their first purchase, <strong className="text-white">both of you earn bonus points</strong>. The top referrer each quarter wins <strong className="text-[#FFD700]">$200 in reward points</strong>!</p>
                </div>
              </div>
            </div>
          </Section>

          {/* Tier Multipliers */}
          <Section icon={TrendingUp} iconColor="#FFD700" title="Loyalty Tiers & Multipliers" delay={0.15}>
            <p className="text-xs text-[#A1A1AA] mb-5">
              Your tier is based on <strong className="text-white">lifetime points earned</strong>. The higher your tier, the faster you earn. Tiers never expire.
            </p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {tiers.map(tier => (
                <div key={tier.name} className="p-4 bg-[#111] border border-white/5 text-center" style={{ borderColor: `${tier.color}30` }}>
                  <div className="w-10 h-10 mx-auto mb-3 flex items-center justify-center" style={{ backgroundColor: `${tier.color}20` }}>
                    <Star className="w-5 h-5" style={{ color: tier.color }} />
                  </div>
                  <p className="text-sm font-black" style={{ color: tier.color }}>{tier.name}</p>
                  <p className="text-2xl font-black text-white my-1">{tier.multiplier}x</p>
                  <p className="text-[10px] text-[#52525B]">point multiplier</p>
                  <div className="h-px bg-white/10 my-3" />
                  <p className="text-[10px] text-[#52525B]">{formatMin(tier.minPoints)}+ lifetime pts</p>
                  <ul className="mt-3 space-y-1.5 text-left">
                    {(tier.perks || []).map((perk, i) => {
                      // Dynamically update perk text to reflect actual multiplier
                      let displayPerk = perk;
                      if (/\d+\.?\d*x point multiplier/i.test(perk)) {
                        displayPerk = `${tier.multiplier}x point multiplier on all purchases`;
                      } else if (/Earn \d+\.?\d* point/i.test(perk)) {
                        const ptsPerDollar = settings.pointsPerDollar * tier.multiplier;
                        displayPerk = `Earn ${ptsPerDollar} point${ptsPerDollar !== 1 ? 's' : ''} per $1 spent`;
                      }
                      return (
                        <li key={i} className="flex items-start gap-1.5">
                          <Check className="w-3 h-3 flex-shrink-0 mt-0.5" style={{ color: tier.color }} />
                          <span className="text-[10px] text-[#A1A1AA]">{displayPerk}</span>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              ))}
            </div>
          </Section>

          {/* Referral Program */}
          <Section icon={Users} iconColor="#007AFF" title="Referral Rewards" delay={0.2}>
            <div className="space-y-4">
              <div className="grid md:grid-cols-3 gap-4">
                <div className="p-4 bg-[#111] border border-white/5 text-center">
                  <div className="text-3xl font-black text-[#FF3B30] mb-1">1</div>
                  <p className="text-xs font-bold text-white mb-1">Share Your Link</p>
                  <p className="text-[10px] text-[#52525B]">Get your unique referral URL from your account or the share button in the menu</p>
                </div>
                <div className="p-4 bg-[#111] border border-white/5 text-center">
                  <div className="text-3xl font-black text-[#FF3B30] mb-1">2</div>
                  <p className="text-xs font-bold text-white mb-1">Friends Shop</p>
                  <p className="text-[10px] text-[#52525B]">When they make their first purchase using your link, you both earn reward points</p>
                </div>
                <div className="p-4 bg-[#111] border border-white/5 text-center">
                  <div className="text-3xl font-black text-[#FF3B30] mb-1">3</div>
                  <p className="text-xs font-bold text-white mb-1">Win Big</p>
                  <p className="text-[10px] text-[#52525B]">Top referrer each quarter wins <strong className="text-[#FFD700]">$200 in reward points</strong></p>
                </div>
              </div>
              <p className="text-xs text-[#A1A1AA]">
                The referral leaderboard is live and public — compete with other members for the quarterly grand prize. Share on social media for maximum visibility!
              </p>
            </div>
          </Section>

          {/* Price Match */}
          <Section icon={Shield} iconColor="#FFD700" title="Price Match Guarantee" delay={0.25}>
            <div className="bg-[#FFD700]/5 border border-[#FFD700]/20 p-5 mb-4">
              <p className="text-sm font-bold text-[#FFD700] mb-2">EXCLUSIVE FOR GOLD & PLATINUM MEMBERS</p>
              <p className="text-xs text-[#A1A1AA] leading-relaxed">
                Found a peptide cheaper at a competitor? Paste their product URL and our system will verify the price. If confirmed, <strong className="text-white">we beat it by $1</strong> — applied directly to your cart for 24 hours. If we can't auto-verify, our team will manually review within 24 hours.
              </p>
              <p className="text-[10px] text-[#52525B] mt-2">Gold and Platinum members may submit one price match per week.</p>
            </div>
          </Section>

          {/* How to Redeem */}
          <Section icon={Gift} iconColor="#AF52DE" title="Redeeming Your Points" delay={0.3}>
            <div className="space-y-3">
              <div className="flex items-start gap-3">
                <Check className="w-4 h-4 text-[#AF52DE] flex-shrink-0 mt-0.5" />
                <p className="text-xs text-[#A1A1AA]"><strong className="text-white">{settings.redemptionRate} points = ${(settings.redemptionRate / settings.redemptionRate).toFixed(2)} off</strong> your order at checkout</p>
              </div>
              <div className="flex items-start gap-3">
                <Check className="w-4 h-4 text-[#AF52DE] flex-shrink-0 mt-0.5" />
                <p className="text-xs text-[#A1A1AA]">Minimum redemption: <strong className="text-white">{settings.minRedemption} points (${(settings.minRedemption / settings.redemptionRate).toFixed(2)})</strong></p>
              </div>
              <div className="flex items-start gap-3">
                <Check className="w-4 h-4 text-[#AF52DE] flex-shrink-0 mt-0.5" />
                <p className="text-xs text-[#A1A1AA]">Points can be applied during checkout — just select how many to use</p>
              </div>
              <div className="flex items-start gap-3">
                <Check className="w-4 h-4 text-[#AF52DE] flex-shrink-0 mt-0.5" />
                <p className="text-xs text-[#A1A1AA]">Points <strong className="text-white">never expire</strong> as long as your account is active</p>
              </div>
            </div>
          </Section>

          {/* Grand Finale */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.35 }}
            className="text-center py-12"
          >
            <div className="bg-gradient-to-b from-[#FF3B30]/5 to-transparent border border-[#FF3B30]/20 p-8 md:p-12">
              <Trophy className="w-10 h-10 text-[#FFD700] mx-auto mb-4" />
              <h2 className="text-2xl md:text-3xl font-black text-white mb-3">
                WE ARE CONFIDENT THAT
              </h2>
              <p className="text-xl md:text-2xl font-black text-[#FF3B30] mb-6">
                NO OTHER RESEARCH SITE IS OFFERING YOU ALL OF THIS!
              </p>
              <p className="text-sm text-[#A1A1AA] max-w-lg mx-auto mb-8">
                Loyalty points, tier multipliers, referral rewards, a quarterly prize pool, newsletter bonuses, 
                and an industry-first Price Match Guarantee — all designed to reward your research.
              </p>
              <Link to="/shop">
                <Button className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-12 text-sm font-black tracking-wide">
                  START EARNING NOW <ArrowRight className="w-4 h-4 ml-2" />
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export default RewardsPage;
