import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FlaskConical } from 'lucide-react';
import { useCustomerAuth } from '../context/CustomerAuthContext';

export const WelcomeBackBanner = () => {
  const { isLoggedIn, customer } = useCustomerAuth();

  if (!isLoggedIn || !customer) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gradient-to-r from-[#FF3B30]/10 to-[#FF9500]/10 border-b border-[#FF3B30]/20"
      data-testid="welcome-back-banner"
    >
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-3 flex items-center justify-between">
        <p className="text-sm text-white">
          Welcome back, <span className="font-semibold text-[#FF3B30]">{customer.firstName}</span> — ready to continue your research?
        </p>
        <Link to="/shop" className="flex items-center gap-1.5 text-xs font-semibold text-[#FF9500] hover:text-white transition-colors" data-testid="welcome-shop-link">
          <FlaskConical className="w-3.5 h-3.5" />
          Shop Now
        </Link>
      </div>
    </motion.div>
  );
};
