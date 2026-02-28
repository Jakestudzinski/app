import { Link } from 'react-router-dom';
import { FlaskConical, Mail, MapPin, FileText, Shield, Phone } from 'lucide-react';
import { NewsletterSignup } from './NewsletterSignup';

export const Footer = () => {
  return (
    <footer className="bg-[#050505] footer-border" data-testid="footer">
      {/* Disclaimer banner */}
      <div className="bg-[#0A0A0A] border-b border-white/5 py-6">
        <div className="max-w-7xl mx-auto px-4 md:px-8">
          <div className="disclaimer-banner px-6 py-4">
            <div className="flex items-start gap-3">
              <Shield className="w-5 h-5 text-[#FF3B30] mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-semibold text-white mb-1">Research Use Only</p>
                <p className="text-xs text-[#A1A1AA] leading-relaxed">
                  All products sold by Red Pepper Labs are intended strictly for in-vitro research and 
                  laboratory use only. They are not intended for human or animal consumption, therapeutic 
                  use, or any clinical application. By purchasing, you confirm you are a qualified researcher 
                  or industry professional.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main footer */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-16">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-12">
          {/* Brand */}
          <div>
            <Link to="/" className="flex items-center gap-3 mb-6">
              <img 
                src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg" 
                alt="Red Pepper Labs" 
                className="h-16 w-16 object-contain"
              />
            </Link>
            <h3 className="text-xl font-bold text-white mb-2">Red Pepper Labs</h3>
            <p className="text-sm text-[#A1A1AA] leading-relaxed">
              Premium research peptides and compounds for the scientific community.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-sm font-semibold text-white uppercase tracking-widest mb-6">
              Quick Links
            </h4>
            <ul className="space-y-3">
              <li>
                <Link to="/shop" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors">
                  Shop Products
                </Link>
              </li>
              <li>
                <Link to="/coa" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors">
                  Certificates of Analysis
                </Link>
              </li>
              <li>
                <Link to="/about" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors">
                  About Us
                </Link>
              </li>
              <li>
                <Link to="/contact" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors">
                  Contact
                </Link>
              </li>
            </ul>
          </div>

          {/* Legal */}
          <div>
            <h4 className="text-sm font-semibold text-white uppercase tracking-widest mb-6">
              Legal
            </h4>
            <ul className="space-y-3">
              <li>
                <Link to="/terms" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors flex items-center gap-2">
                  <FileText className="w-4 h-4" />
                  Terms & Conditions
                </Link>
              </li>
              <li>
                <Link to="/privacy" className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors flex items-center gap-2">
                  <Shield className="w-4 h-4" />
                  Privacy Policy
                </Link>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="text-sm font-semibold text-white uppercase tracking-widest mb-6">
              Contact
            </h4>
            <ul className="space-y-3 mb-6">
              <li className="flex items-center gap-3 text-sm text-[#A1A1AA]">
                <Mail className="w-4 h-4 text-[#FF3B30]" />
                support@redpep.shop
              </li>
            </ul>
            
            {/* Newsletter in footer */}
            <NewsletterSignup variant="compact" />
          </div>
        </div>

        {/* Bottom */}
        <div className="mt-16 pt-8 border-t border-white/10">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-xs text-[#52525B]">
              © {new Date().getFullYear()} Red Pepper Labs. All rights reserved.
            </p>
            <p className="text-xs text-[#52525B] text-center">
              All products are for research purposes only. Not for human or animal consumption.
            </p>
            <div className="flex items-center gap-4">
              <Link to="/partners" className="text-xs text-[#52525B]/50 hover:text-[#52525B] transition-colors" data-testid="partner-footer-link">
                Partners
              </Link>
              <Link to="/admin" className="text-xs text-[#52525B]/50 hover:text-[#52525B] transition-colors" data-testid="admin-footer-link">
                Admin
              </Link>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
