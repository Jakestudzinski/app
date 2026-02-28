import { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Menu, X, ShoppingCart, Share2, User, Copy, Check, Trophy, Send } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Dialog, DialogContent } from './ui/dialog';
import { useCart } from '../context/CartContext';
import { useCustomerAuth } from '../context/CustomerAuthContext';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const navLinks = [
  { name: 'Home', path: '/' },
  { name: 'Shop', path: '/shop' },
  { name: 'Rewards', path: '/rewards' },
  { name: 'COA', path: '/coa' },
  { name: 'Track Order', path: '/track-order' },
  { name: 'About', path: '/about' },
  { name: 'Contact', path: '/contact' },
];

export const Header = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [referralOpen, setReferralOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  const [referralCode, setReferralCode] = useState('');
  const [claimStatus, setClaimStatus] = useState({ canClaim: false, claims: [], currentCycle: null });
  const [claimForm, setClaimForm] = useState({ platform: 'tiktok', postUrl: '' });
  const [claimMsg, setClaimMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const location = useLocation();
  const { getItemCount, setIsCartOpen } = useCart();
  const { isLoggedIn, customer, token } = useCustomerAuth();
  const itemCount = getItemCount();

  const openReferralModal = async () => {
    setReferralOpen(true);
    setClaimMsg('');
    if (token) {
      try {
        const [codeRes, statusRes] = await Promise.all([
          fetch(`${BACKEND_URL}/api/auth/referral-code`, { headers: { Authorization: `Bearer ${token}` } }),
          fetch(`${BACKEND_URL}/api/auth/social-referral-status`, { headers: { Authorization: `Bearer ${token}` } }),
        ]);
        if (codeRes.ok) {
          const d = await codeRes.json();
          setReferralCode(d.referralCode || '');
        }
        if (statusRes.ok) {
          setClaimStatus(await statusRes.json());
        }
      } catch {}
    }
  };

  const submitClaim = async () => {
    if (!claimForm.postUrl.trim()) return;
    setSubmitting(true);
    setClaimMsg('');
    try {
      const res = await fetch(`${BACKEND_URL}/api/auth/social-referral-claim`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ ...claimForm, referralCode }),
      });
      const data = await res.json();
      if (res.ok) {
        setClaimMsg(data.message || 'Claim submitted!');
        setClaimForm({ platform: 'tiktok', postUrl: '' });
        // Refresh status
        const sr = await fetch(`${BACKEND_URL}/api/auth/social-referral-status`, { headers: { Authorization: `Bearer ${token}` } });
        if (sr.ok) setClaimStatus(await sr.json());
      } else {
        setClaimMsg(data.detail || 'Error submitting claim');
      }
    } catch { setClaimMsg('Failed to submit'); }
    setSubmitting(false);
  };

  const copyCode = () => {
    if (referralCode) {
      navigator.clipboard.writeText(referralCode);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <>
      {/* Research disclaimer banner */}
      <div className="bg-[#0A0A0A] border-b border-white/5 py-2">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <p className="text-xs text-center text-[#A1A1AA] tracking-wide">
            <span className="text-[#FF3B30] font-semibold">RESEARCH USE ONLY</span>
            {' '}— All products are intended strictly for laboratory research. Not for human consumption.
          </p>
        </div>
      </div>

      {/* Main header */}
      <header className="sticky top-0 z-50 glass border-b border-white/10" data-testid="main-header">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="flex items-center justify-between h-20">
            {/* Logo */}
            <Link to="/" className="flex items-center gap-3" data-testid="logo-link">
              <img 
                src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg" 
                alt="Red Pepper Labs" 
                className="h-[75px] w-[75px] object-contain"
              />
              <div className="hidden sm:block">
                <h1 className="text-xl font-bold text-white tracking-tight">Red Pepper Labs</h1>
                <p className="text-[10px] text-[#A1A1AA] tracking-widest uppercase">Research Supply</p>
              </div>
            </Link>

            {/* Desktop Navigation */}
            <nav className="hidden md:flex items-center gap-8" data-testid="desktop-nav">
              {navLinks.map((link) => (
                <Link
                  key={link.path}
                  to={link.path}
                  className={`nav-link text-sm font-medium tracking-wide transition-colors ${
                    location.pathname === link.path
                      ? 'text-[#FF3B30]'
                      : 'text-[#A1A1AA] hover:text-white'
                  }`}
                  data-testid={`nav-${link.name.toLowerCase()}`}
                >
                  {link.name}
                </Link>
              ))}
            </nav>

            {/* Actions */}
            <div className="flex items-center gap-4">
              {/* Account / Login */}
              <Link
                to={isLoggedIn ? '/account' : '/auth'}
                className="relative p-2 text-[#A1A1AA] hover:text-white transition-colors"
                data-testid="account-link"
              >
                <User className="w-5 h-5" />
              </Link>

              {/* Cart button */}
              <button
                onClick={() => setIsCartOpen(true)}
                className="relative p-2 text-[#A1A1AA] hover:text-white transition-colors"
                data-testid="cart-icon-btn"
              >
                <ShoppingCart className="w-6 h-6" />
                {itemCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-5 h-5 bg-[#FF3B30] text-white text-xs font-bold rounded-full flex items-center justify-center">
                    {itemCount > 99 ? '99+' : itemCount}
                  </span>
                )}
              </button>

              <Button
                onClick={openReferralModal}
                className="hidden sm:flex items-center gap-2 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-6 h-10 font-semibold tracking-wide btn-glow"
                data-testid="referrals-btn"
              >
                <Share2 className="w-4 h-4" />
                Referrals
              </Button>

              {/* Mobile menu button */}
              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="md:hidden p-2 text-white"
                data-testid="mobile-menu-btn"
              >
                {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
              </button>
            </div>
          </div>
        </div>

        {/* Mobile menu */}
        <AnimatePresence>
          {mobileMenuOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="md:hidden mobile-menu border-t border-white/10"
              data-testid="mobile-menu"
            >
              <nav className="px-4 py-6 space-y-4">
                {navLinks.map((link) => (
                  <Link
                    key={link.path}
                    to={link.path}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`block py-2 text-lg font-medium ${
                      location.pathname === link.path
                        ? 'text-[#FF3B30]'
                        : 'text-white'
                    }`}
                  >
                    {link.name}
                  </Link>
                ))}
                <Link to="/cart" onClick={() => setMobileMenuOpen(false)} className="block py-2 text-lg font-medium text-white">
                  Cart ({itemCount})
                </Link>
                <Link to={isLoggedIn ? '/account' : '/auth'} onClick={() => setMobileMenuOpen(false)} className="block py-2 text-lg font-medium text-white" data-testid="mobile-account-link">
                  {isLoggedIn ? 'My Account' : 'Sign In'}
                </Link>
                <button
                  onClick={() => { setMobileMenuOpen(false); openReferralModal(); }}
                  className="block pt-4 w-full"
                  data-testid="mobile-referrals-btn"
                >
                  <Button className="w-full bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-12 font-semibold flex items-center justify-center gap-2">
                    <Share2 className="w-4 h-4" /> Referrals
                  </Button>
                </button>
              </nav>
            </motion.div>
          )}
        </AnimatePresence>
      </header>

      {/* Referral Program Modal */}
      <Dialog open={referralOpen} onOpenChange={setReferralOpen}>
        <DialogContent className="bg-[#0A0A0A] border border-white/10 max-w-lg p-0 rounded-none max-h-[85vh] overflow-y-auto" data-testid="referral-modal">
          {/* Header */}
          <div className="bg-gradient-to-r from-[#FF3B30] to-[#FF9500] p-5">
            <div className="flex items-center gap-3 mb-1">
              <Share2 className="w-5 h-5 text-white" />
              <h2 className="text-lg font-bold text-white tracking-tight">Referral Program</h2>
            </div>
            <p className="text-white/80 text-sm">Share your link. When someone buys, you save 33%.</p>
          </div>

          <div className="p-5 space-y-5">
            {/* How It Works */}
            <div>
              <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3">How It Works</h3>
              <div className="space-y-2.5">
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-5 h-5 bg-[#FF3B30] text-white text-[10px] font-bold flex items-center justify-center">1</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Sign in</span> and get your unique referral code.
                  </p>
                </div>
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-5 h-5 bg-[#FF3B30] text-white text-[10px] font-bold flex items-center justify-center">2</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Post</span> your code on TikTok or Twitter and tag us:
                  </p>
                </div>
                <div className="ml-8 flex gap-3">
                  <div className="bg-[#1C1C1E] border border-white/10 px-3 py-1.5 flex-1">
                    <p className="text-[10px] text-[#52525B] uppercase mb-0.5">TikTok</p>
                    <p className="text-sm text-white font-semibold" data-testid="tiktok-handle">@redpepshop</p>
                  </div>
                  <div className="bg-[#1C1C1E] border border-white/10 px-3 py-1.5 flex-1">
                    <p className="text-[10px] text-[#52525B] uppercase mb-0.5">Twitter / X</p>
                    <p className="text-sm text-white font-semibold" data-testid="twitter-handle">@redpeplabs</p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-5 h-5 bg-[#FF3B30] text-white text-[10px] font-bold flex items-center justify-center">3</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">When someone buys through your link, you earn <span className="text-[#34C759] font-bold">33% off</span></span> your next order — single vial or bulk. Submit your post link below or DM us to claim.
                  </p>
                </div>
              </div>
            </div>

            {/* 90-Day Contest */}
            <div className="bg-gradient-to-br from-[#FFD700]/10 to-[#FF9500]/5 border border-[#FFD700]/20 p-4" data-testid="contest-section">
              <div className="flex items-center gap-2 mb-2">
                <Trophy className="w-4 h-4 text-[#FFD700]" />
                <h3 className="text-sm font-bold text-[#FFD700]">90-Day Referral Contest</h3>
              </div>
              <p className="text-xs text-[#A1A1AA] mb-2">
                Every <span className="text-white font-semibold">90 days</span>, the customer who generates the <span className="text-[#FFD700] font-bold">most purchases</span> from their social media referrals wins <span className="text-[#34C759] font-bold">$200 in reward points</span>.
              </p>
              {claimStatus.currentCycle && (
                <div className="flex items-center gap-4 text-[10px]">
                  <span className="text-[#52525B]">Current cycle ends: <span className="text-[#A1A1AA]">{claimStatus.currentCycle.endDate?.slice(0, 10)}</span></span>
                  <span className="text-[#FFD700] font-semibold">{claimStatus.currentCycle.daysRemaining} days left</span>
                </div>
              )}

              {/* Percentile Ranking */}
              {isLoggedIn && claimStatus.contest && (
                <div className="mt-3 pt-3 border-t border-[#FFD700]/10" data-testid="percentile-section">
                  {claimStatus.contest.rank ? (
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="text-xs text-[#A1A1AA]">
                          Your rank: <span className="text-white font-bold">#{claimStatus.contest.rank}</span> of {claimStatus.contest.totalParticipants}
                        </span>
                        <span className="text-xs font-bold" style={{ color: claimStatus.contest.percentile >= 75 ? '#34C759' : claimStatus.contest.percentile >= 50 ? '#FFD700' : '#FF9500' }} data-testid="percentile-value">
                          Top {100 - claimStatus.contest.percentile}%
                        </span>
                      </div>
                      <div className="w-full h-1.5 bg-white/10 overflow-hidden">
                        <div
                          className="h-full transition-all duration-500"
                          style={{
                            width: `${claimStatus.contest.percentile}%`,
                            backgroundColor: claimStatus.contest.percentile >= 75 ? '#34C759' : claimStatus.contest.percentile >= 50 ? '#FFD700' : '#FF9500',
                          }}
                        />
                      </div>
                      <p className="text-[10px] text-[#52525B] mt-1">
                        {claimStatus.contest.myBuys} referred buy{claimStatus.contest.myBuys !== 1 ? 's' : ''} this cycle
                        {claimStatus.contest.rank > 1 && ' — Keep sharing to climb the leaderboard!'}
                        {claimStatus.contest.rank === 1 && ' — You\'re in the lead!'}
                      </p>
                    </div>
                  ) : claimStatus.contest.totalParticipants > 0 ? (
                    <p className="text-[10px] text-[#FF9500]">
                      {claimStatus.contest.totalParticipants} participant{claimStatus.contest.totalParticipants !== 1 ? 's' : ''} in this cycle. Start sharing to gain ground!
                    </p>
                  ) : (
                    <p className="text-[10px] text-[#A1A1AA]">
                      Be the first to enter this cycle! Submit a post to start competing.
                    </p>
                  )}
                </div>
              )}
            </div>

            {/* Your Code & Claim Form */}
            {isLoggedIn ? (
              <div className="space-y-3">
                {referralCode && (
                  <div className="bg-[#1C1C1E] border border-[#FF3B30]/30 p-3" data-testid="referral-code-section">
                    <p className="text-[10px] text-[#A1A1AA] mb-1.5">Your Referral Link</p>
                    <div className="flex items-center gap-2 mb-2">
                      <code className="flex-1 bg-[#0A0A0A] border border-white/10 px-3 py-2 text-sm font-mono font-bold text-[#FF9500] truncate" data-testid="referral-link-display">
                        {window.location.origin}/r/{referralCode}
                      </code>
                      <Button
                        onClick={() => { navigator.clipboard.writeText(`${window.location.origin}/r/${referralCode}`); setCopied(true); setTimeout(() => setCopied(false), 2000); }}
                        variant="outline"
                        className="border-white/10 text-white rounded-none h-9 px-2.5"
                        data-testid="copy-link-btn"
                      >
                        {copied ? <Check className="w-4 h-4 text-[#34C759]" /> : <Copy className="w-4 h-4" />}
                      </Button>
                    </div>
                    <p className="text-[10px] text-[#52525B]">Code: <span className="text-[#A1A1AA] font-mono">{referralCode}</span> — share the link or code</p>
                  </div>
                )}

                {/* Submit Claim Form */}
                {claimStatus.canClaim ? (
                  <div className="bg-[#1C1C1E] border border-white/10 p-3" data-testid="claim-form">
                    <p className="text-xs font-semibold text-white mb-2 flex items-center gap-1.5">
                      <Send className="w-3 h-3 text-[#FF3B30]" /> Submit Your Post for 33% Off
                    </p>
                    <div className="flex gap-2 mb-2">
                      <select
                        value={claimForm.platform}
                        onChange={e => setClaimForm(f => ({ ...f, platform: e.target.value }))}
                        className="bg-[#0A0A0A] border border-white/10 text-white text-xs h-8 px-2 rounded-none"
                        data-testid="claim-platform-select"
                      >
                        <option value="tiktok">TikTok</option>
                        <option value="twitter">Twitter / X</option>
                      </select>
                      <Input
                        placeholder="Paste your post URL..."
                        value={claimForm.postUrl}
                        onChange={e => setClaimForm(f => ({ ...f, postUrl: e.target.value }))}
                        className="flex-1 bg-[#0A0A0A] border-white/10 h-8 rounded-none text-white text-xs"
                        data-testid="claim-url-input"
                      />
                    </div>
                    <Button
                      onClick={submitClaim}
                      disabled={submitting || !claimForm.postUrl.trim()}
                      className="w-full bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-8 text-xs font-semibold"
                      data-testid="submit-claim-btn"
                    >
                      {submitting ? 'Submitting...' : 'Submit Claim'}
                    </Button>
                    {claimMsg && (
                      <p className={`text-xs mt-1.5 ${claimMsg.includes('Error') || claimMsg.includes('Failed') || claimMsg.includes('already') || claimMsg.includes('only') || claimMsg.includes('location') ? 'text-[#FF3B30]' : 'text-[#34C759]'}`} data-testid="claim-message">
                        {claimMsg}
                      </p>
                    )}
                  </div>
                ) : (
                  <div className="bg-[#1C1C1E] border border-[#FF9500]/20 p-3 text-center">
                    <p className="text-xs text-[#FF9500]">You've already submitted a claim. Next claim available in 90 days.</p>
                  </div>
                )}

                {/* Recent Claims */}
                {claimStatus.claims?.length > 0 && (
                  <div>
                    <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">Your Claims</p>
                    {claimStatus.claims.slice(0, 3).map(c => (
                      <div key={c.id} className="flex items-center justify-between py-1.5 border-b border-white/5 text-xs">
                        <span className="text-[#A1A1AA]">{c.platform} - {c.createdAt?.slice(0, 10)}</span>
                        <span className={`font-semibold ${c.status === 'approved' ? 'text-[#34C759]' : c.status === 'rejected' ? 'text-[#FF3B30]' : 'text-[#FF9500]'}`}>
                          {c.status}{c.promoCode ? `: ${c.promoCode}` : ''}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div className="bg-[#1C1C1E] border border-white/10 p-4 text-center" data-testid="referral-login-prompt">
                <p className="text-sm text-[#A1A1AA] mb-3">Sign in to get your referral code and submit claims</p>
                <Link to="/auth" onClick={() => setReferralOpen(false)} className="inline-block">
                  <Button className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-6 h-9 text-sm font-semibold" data-testid="referral-signin-btn">
                    Sign In
                  </Button>
                </Link>
              </div>
            )}

            {/* Rules */}
            <div className="border-t border-white/10 pt-3">
              <h3 className="text-[10px] font-bold text-white uppercase tracking-wider mb-1.5">Rules & Terms</h3>
              <ul className="space-y-1 text-[11px] text-[#52525B]">
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> When someone purchases through your referral link, <span className="text-white font-semibold">you get 33% off</span> your next order.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> 33% applies to <span className="text-[#A1A1AA] font-medium">single vial or bulk ordering</span> — once per 90 days per claim.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> <span className="text-[#FF9500] font-semibold">Cannot</span> be combined with other promotions or discounts.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> Post must tag <span className="text-[#A1A1AA]">@redpepshop</span> (TikTok) or <span className="text-[#A1A1AA]">@redpeplabs</span> (Twitter/X).</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> Post must be <span className="text-[#A1A1AA] font-medium">public</span> and remain live for at least 7 days.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> One claim per customer every <span className="text-[#A1A1AA] font-medium">90 days</span>. IP tracked.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> <span className="text-[#FFD700]">Contest:</span> Top referrer each 90-day cycle wins <span className="text-[#34C759]">$200 in reward points</span>.</li>
                <li className="flex gap-1.5"><span className="text-[#FF3B30]">-</span> Red Pepper Labs reserves the right to approve or deny any claim.</li>
              </ul>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};

export default Header;
