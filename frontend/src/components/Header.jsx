import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Menu, X, ShoppingCart, Share2, User, Copy, Check } from 'lucide-react';
import { Button } from './ui/button';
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
  const location = useLocation();
  const { getItemCount, setIsCartOpen } = useCart();
  const { isLoggedIn, customer, token } = useCustomerAuth();
  const itemCount = getItemCount();

  const openReferralModal = async () => {
    setReferralOpen(true);
    if (token) {
      try {
        const res = await fetch(`${BACKEND_URL}/api/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (res.ok) {
          const data = await res.json();
          setReferralCode(data.referralCode || '');
        }
      } catch {}
    }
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
    </>
  );
};

export default Header;
