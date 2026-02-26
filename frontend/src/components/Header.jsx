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
                className="h-14 w-14 object-contain"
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
        <DialogContent className="bg-[#0A0A0A] border border-white/10 max-w-lg p-0 rounded-none" data-testid="referral-modal">
          {/* Header */}
          <div className="bg-gradient-to-r from-[#FF3B30] to-[#FF9500] p-6">
            <div className="flex items-center gap-3 mb-2">
              <Share2 className="w-6 h-6 text-white" />
              <h2 className="text-xl font-bold text-white tracking-tight">Referral Program</h2>
            </div>
            <p className="text-white/80 text-sm">Share. Post. Save 33%.</p>
          </div>

          <div className="p-6 space-y-5">
            {/* How It Works */}
            <div>
              <h3 className="text-sm font-bold text-white uppercase tracking-wider mb-3">How It Works</h3>
              <div className="space-y-3">
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 bg-[#FF3B30] text-white text-xs font-bold flex items-center justify-center">1</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Get your unique referral code</span> — sign in to your account to receive your personal code.
                  </p>
                </div>
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 bg-[#FF3B30] text-white text-xs font-bold flex items-center justify-center">2</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Post on TikTok or Twitter</span> — create a post featuring your referral code and tag us:
                  </p>
                </div>
                <div className="ml-9 flex gap-4">
                  <div className="bg-[#1C1C1E] border border-white/10 px-3 py-2 flex-1">
                    <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-0.5">TikTok</p>
                    <p className="text-sm text-white font-semibold" data-testid="tiktok-handle">@redpepshop</p>
                  </div>
                  <div className="bg-[#1C1C1E] border border-white/10 px-3 py-2 flex-1">
                    <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-0.5">Twitter / X</p>
                    <p className="text-sm text-white font-semibold" data-testid="twitter-handle">@redpeplabs</p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 bg-[#FF3B30] text-white text-xs font-bold flex items-center justify-center">3</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Send us proof</span> — DM us on the platform or email <span className="text-[#FF9500]">support@redpep.shop</span> with a link to your post.
                  </p>
                </div>
                <div className="flex gap-3">
                  <span className="flex-shrink-0 w-6 h-6 bg-[#FF3B30] text-white text-xs font-bold flex items-center justify-center">4</span>
                  <p className="text-sm text-[#A1A1AA]">
                    <span className="text-white font-semibold">Receive 33% off a single vial</span> — once verified, we'll send you a one-time promo code.
                  </p>
                </div>
              </div>
            </div>

            {/* Your Code */}
            {isLoggedIn && referralCode ? (
              <div className="bg-[#1C1C1E] border border-[#FF3B30]/30 p-4" data-testid="referral-code-section">
                <p className="text-xs text-[#A1A1AA] mb-2">Your Referral Code</p>
                <div className="flex items-center gap-3">
                  <code className="flex-1 bg-[#0A0A0A] border border-white/10 px-4 py-2.5 text-lg font-mono font-bold text-[#FF9500] tracking-widest" data-testid="referral-code-display">
                    {referralCode}
                  </code>
                  <Button
                    onClick={copyCode}
                    variant="outline"
                    className="border-white/10 text-white rounded-none h-10 px-3"
                    data-testid="copy-code-btn"
                  >
                    {copied ? <Check className="w-4 h-4 text-[#34C759]" /> : <Copy className="w-4 h-4" />}
                  </Button>
                </div>
              </div>
            ) : (
              <div className="bg-[#1C1C1E] border border-white/10 p-4 text-center" data-testid="referral-login-prompt">
                <p className="text-sm text-[#A1A1AA] mb-3">Sign in to get your unique referral code</p>
                <Link
                  to="/auth"
                  onClick={() => setReferralOpen(false)}
                  className="inline-block"
                >
                  <Button className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-6 h-9 text-sm font-semibold" data-testid="referral-signin-btn">
                    Sign In
                  </Button>
                </Link>
              </div>
            )}

            {/* Rules */}
            <div className="border-t border-white/10 pt-4">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-2">Rules & Terms</h3>
              <ul className="space-y-1.5 text-xs text-[#52525B]">
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> Discount applies to <span className="text-[#A1A1AA] font-medium">one single vial</span> per referral post.</li>
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> <span className="text-[#FF9500] font-semibold">Cannot</span> be combined with any other promotions, promo codes, or discounts.</li>
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> Post must tag <span className="text-[#A1A1AA]">@redpepshop</span> (TikTok) or <span className="text-[#A1A1AA]">@redpeplabs</span> (Twitter/X) to qualify.</li>
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> Post must be <span className="text-[#A1A1AA] font-medium">public</span> and remain live for at least 7 days.</li>
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> Red Pepper Labs reserves the right to approve or deny any referral claim.</li>
                <li className="flex gap-2"><span className="text-[#FF3B30]">-</span> One referral reward per customer per 30-day period.</li>
              </ul>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};

export default Header;
