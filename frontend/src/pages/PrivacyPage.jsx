import { motion } from 'framer-motion';
import { Shield, Lock, Eye, Server, UserCheck, Mail } from 'lucide-react';
import { SEOHead } from '../components/SEOHead';

const sections = [
  {
    icon: Eye,
    title: 'INFORMATION WE COLLECT',
    content: `We collect information you provide directly: name, email address, shipping address, and payment information when you place an order. We also automatically collect certain technical data including IP address, browser type, and pages visited to improve our services and ensure site security.`
  },
  {
    icon: Server,
    title: 'HOW WE USE YOUR INFORMATION',
    content: `Your information is used to process and fulfill orders, communicate order updates and shipping notifications, respond to customer service inquiries, send promotional emails (only with your consent), improve our website and services, and prevent fraudulent transactions.`
  },
  {
    icon: Lock,
    title: 'DATA PROTECTION',
    content: `We implement industry-standard security measures including SSL encryption for all data transmission, secure payment processing through WooCommerce, and restricted access to personal information. We never store complete credit card numbers on our servers.`
  },
  {
    icon: UserCheck,
    title: 'YOUR RIGHTS',
    content: `You have the right to access, correct, or delete your personal data at any time. You may opt out of marketing communications by clicking the unsubscribe link in any email or contacting us directly. We will respond to data access requests within 30 days.`
  },
  {
    icon: Shield,
    title: 'INFORMATION SHARING',
    content: `We do not sell, trade, or rent your personal information to third parties. We may share information with trusted service providers who assist in operating our website, processing payments, or delivering orders, subject to confidentiality agreements. We may disclose information when required by law.`
  },
  {
    icon: Mail,
    title: 'COOKIES & TRACKING',
    content: `Our website uses cookies to enhance your browsing experience, remember your preferences, and analyze site traffic. You can control cookie settings through your browser. Disabling cookies may affect certain website functionality.`
  },
  {
    title: 'DATA RETENTION',
    content: `We retain your personal information for as long as your account is active or as needed to provide services. Order records are kept for a minimum of 3 years for legal and accounting purposes. You may request deletion of your account data at any time.`
  },
  {
    title: 'CHILDREN\'S PRIVACY',
    content: `Our website and products are not intended for individuals under 21 years of age. We do not knowingly collect personal information from minors. If we become aware that we have collected data from a minor, we will promptly delete it.`
  },
  {
    title: 'CHANGES TO THIS POLICY',
    content: `We may update this privacy policy periodically. Changes will be posted on this page with an updated revision date. Continued use of our website after changes constitutes acceptance of the updated policy.`
  },
  {
    title: 'CONTACT US',
    content: `If you have questions about this privacy policy or wish to exercise your data rights, please contact us at support@redpep.shop. We are committed to resolving any concerns about your privacy.`
  },
];

export const PrivacyPage = () => {
  return (
    <div className="min-h-screen py-12" data-testid="privacy-page">
      <SEOHead path="/privacy" />
      <div className="max-w-4xl mx-auto px-4 md:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">Legal</p>
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">PRIVACY POLICY</h1>
          <p className="text-[#A1A1AA]">Last updated: February 2026</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-[#0A0A0A] border border-[#FF3B30]/20 p-6 mb-8"
        >
          <div className="flex items-start gap-3">
            <Shield className="w-5 h-5 text-[#FF3B30] mt-0.5 flex-shrink-0" />
            <div>
              <p className="text-sm font-semibold text-white mb-1">Your Privacy Matters</p>
              <p className="text-xs text-[#A1A1AA] leading-relaxed">
                Red Pepper Labs is committed to protecting your personal information. This policy explains
                how we collect, use, and safeguard your data when you use our website and services.
              </p>
            </div>
          </div>
        </motion.div>

        <div className="space-y-6">
          {sections.map((section, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 + index * 0.05 }}
              className="bg-[#0A0A0A] border border-white/5 p-6"
            >
              <div className="flex items-start gap-3">
                {section.icon && <section.icon className="w-5 h-5 text-[#FF3B30] mt-0.5 flex-shrink-0" />}
                <div>
                  <h2 className="text-sm font-bold text-white uppercase tracking-wider mb-3">
                    {index + 1}. {section.title}
                  </h2>
                  <p className="text-sm text-[#A1A1AA] leading-relaxed">{section.content}</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-12 p-6 bg-[#0A0A0A] border border-white/10 text-center"
        >
          <p className="text-sm text-[#A1A1AA]">
            Questions about our privacy practices? Contact us at{' '}
            <a href="mailto:support@redpep.shop" className="text-[#FF3B30] hover:underline">
              support@redpep.shop
            </a>
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default PrivacyPage;
