import { motion } from 'framer-motion';
import { FileText, Shield, AlertTriangle } from 'lucide-react';
import { SEOHead } from '../components/SEOHead';

const termsContent = [
  {
    title: 'RESEARCH USE ONLY',
    content: `All products sold by Red Pepper Labs are intended strictly for in-vitro research and laboratory use only. They are not intended for human or animal consumption, therapeutic use, or any clinical application. You must be a qualified researcher or industry professional to purchase.`
  },
  {
    title: 'ELIGIBILITY',
    content: `You must be 21 years or older to place an order. By completing a purchase you confirm you are a legal adult and that purchasing research compounds is lawful in your jurisdiction.`
  },
  {
    title: 'ORDERS & PRICING',
    content: `Prices are listed in USD. Bulk pricing applies automatically at 10 or more units of the same product. We reserve the right to cancel or refuse any order at our discretion.`
  },
  {
    title: 'ACCURACY OF INFORMATION',
    content: `We make every effort to ensure product descriptions, concentrations, and batch data are accurate. However, we do not warrant that content is error-free. Always verify specifications against your own analytical standards.`
  },
  {
    title: 'LIMITATION OF LIABILITY',
    content: `Red Pepper Labs is not liable for any direct, indirect, incidental, or consequential damages arising from the use or misuse of products. All risk of use lies solely with the purchaser.`
  },
  {
    title: 'GOVERNING LAW',
    content: `These terms are governed by the laws of the State of Florida, USA. Any disputes shall be resolved in the courts of Florida, USA.`
  },
  {
    title: 'CHANGES TO TERMS',
    content: `We may update these terms at any time. Continued use of the site constitutes acceptance of the updated terms.`
  },
];

export const TermsPage = () => {
  return (
    <div className="min-h-screen py-12" data-testid="terms-page">
      <SEOHead path="/terms" />
      <div className="max-w-4xl mx-auto px-4 md:px-8">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Legal
          </p>
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
            TERMS & CONDITIONS
          </h1>
          <p className="text-[#A1A1AA]">
            Last updated: January 2024
          </p>
        </motion.div>

        {/* Important notice */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-[#FF3B30]/10 border border-[#FF3B30]/30 p-6 mb-12"
        >
          <div className="flex items-start gap-4">
            <AlertTriangle className="w-6 h-6 text-[#FF3B30] flex-shrink-0 mt-1" />
            <div>
              <h3 className="text-lg font-bold text-white mb-2">
                Important Notice
              </h3>
              <p className="text-[#A1A1AA]">
                By placing an order on Red Pepper Labs you agree to the following terms. 
                Please read these terms carefully before making a purchase. If you do not 
                agree with these terms, please do not use our website or purchase our products.
              </p>
            </div>
          </div>
        </motion.div>

        {/* Terms sections */}
        <div className="space-y-8">
          {termsContent.map((section, index) => (
            <motion.div
              key={section.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 + index * 0.05 }}
              className="bg-[#0A0A0A] border border-white/10 p-6"
            >
              <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-3">
                <span className="w-8 h-8 bg-[#FF3B30]/20 flex items-center justify-center text-[#FF3B30] text-sm font-bold">
                  {index + 1}
                </span>
                {section.title}
              </h2>
              <p className="text-[#A1A1AA] leading-relaxed">
                {section.content}
              </p>
            </motion.div>
          ))}
        </div>

        {/* Contact for questions */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-12 p-8 bg-[#0A0A0A] border border-white/10 text-center"
        >
          <Shield className="w-12 h-12 text-[#FF3B30] mx-auto mb-4" />
          <h3 className="text-xl font-bold text-white mb-2">
            Questions About Our Terms?
          </h3>
          <p className="text-[#A1A1AA] mb-4">
            If you have any questions or concerns about these terms, please contact us.
          </p>
          <p className="text-white font-semibold">
            support@redpep.shop
          </p>
        </motion.div>

        {/* Disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-8 text-center"
        >
          <p className="text-xs text-[#52525B]">
            © {new Date().getFullYear()} Red Pepper Labs. All rights reserved. 
            All products are for research purposes only.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default TermsPage;
