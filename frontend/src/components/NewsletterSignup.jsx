import { useState } from 'react';
import { motion } from 'framer-motion';
import { Mail, Gift, CheckCircle2, Loader2, AlertCircle } from 'lucide-react';
import { Input } from './ui/input';
import { Button } from './ui/button';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const NewsletterSignup = ({ variant = 'default' }) => {
  const [email, setEmail] = useState('');
  const [status, setStatus] = useState('idle'); // idle, loading, success, error
  const [message, setMessage] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!email.trim()) {
      setStatus('error');
      setMessage('Please enter your email address');
      return;
    }

    setStatus('loading');

    try {
      const response = await fetch(`${BACKEND_URL}/api/newsletter/subscribe`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email: email.trim() }),
      });

      const data = await response.json();

      if (response.ok && data.success) {
        setStatus('success');
        setMessage(data.message);
        setEmail('');
      } else {
        setStatus('error');
        setMessage(data.detail || 'Something went wrong. Please try again.');
      }
    } catch (error) {
      setStatus('error');
      setMessage('Unable to subscribe. Please try again later.');
    }
  };

  // Compact variant for footer
  if (variant === 'compact') {
    return (
      <div className="w-full">
        <h4 className="text-sm font-semibold text-white uppercase tracking-widest mb-4">
          Get Exclusive Deals
        </h4>
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="flex gap-2">
            <Input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              disabled={status === 'loading' || status === 'success'}
              className="bg-[#1C1C1E] border-white/10 h-10 rounded-none text-white placeholder:text-[#52525B] flex-1"
              data-testid="newsletter-email-compact"
            />
            <Button
              type="submit"
              disabled={status === 'loading' || status === 'success'}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-4 h-10"
              data-testid="newsletter-submit-compact"
            >
              {status === 'loading' ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : status === 'success' ? (
                <CheckCircle2 className="w-4 h-4" />
              ) : (
                <Mail className="w-4 h-4" />
              )}
            </Button>
          </div>
          {message && (
            <p className={`text-xs ${status === 'success' ? 'text-[#34C759]' : 'text-[#FF3B30]'}`}>
              {message}
            </p>
          )}
          {status !== 'success' && (
            <p className="text-[10px] text-[#34C759] font-semibold">get 300 reward points NOW!</p>
          )}
        </form>
      </div>
    );
  }

  // Default full variant
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      className="bg-gradient-to-br from-[#0A0A0A] to-[#1C1C1E] border border-white/10 p-8 md:p-12"
      data-testid="newsletter-section"
    >
      <div className="max-w-2xl mx-auto text-center">
        {/* Icon */}
        <div className="w-16 h-16 bg-[#FF3B30]/10 border border-[#FF3B30]/30 flex items-center justify-center mx-auto mb-6">
          <Gift className="w-8 h-8 text-[#FF3B30]" />
        </div>

        {/* Headline */}
        <h3 className="text-2xl md:text-3xl font-bold text-white mb-3">
          UNLOCK EXCLUSIVE SAVINGS
        </h3>
        <p className="text-[#A1A1AA] mb-4">
          Subscribe to our newsletter for exclusive promotions, early access to new products, 
          and special bulk pricing offers. Research smarter, save more.
        </p>
        <p className="text-sm text-[#FFD700] font-bold mb-8">
          Sign up and get 300 FREE reward points instantly!
        </p>

        {/* Benefits */}
        <div className="flex flex-wrap justify-center gap-6 mb-8">
          {[
            'Exclusive Discounts',
            'Early Access',
            'Bulk Deals',
            'Research Updates',
          ].map((benefit) => (
            <div key={benefit} className="flex items-center gap-2 text-sm text-[#A1A1AA]">
              <CheckCircle2 className="w-4 h-4 text-[#34C759]" />
              {benefit}
            </div>
          ))}
        </div>

        {/* Form */}
        {status === 'success' ? (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#34C759]/10 border border-[#34C759]/30 p-6"
          >
            <CheckCircle2 className="w-12 h-12 text-[#34C759] mx-auto mb-3" />
            <p className="text-white font-semibold mb-1">You're In!</p>
            <p className="text-[#A1A1AA] text-sm">{message}</p>
          </motion.div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-3 max-w-lg mx-auto">
              <div className="relative flex-1">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-[#52525B]" />
                <Input
                  type="email"
                  placeholder="Enter your email address"
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value);
                    if (status === 'error') setStatus('idle');
                  }}
                  disabled={status === 'loading'}
                  className="pl-10 bg-[#050505] border-white/10 h-14 rounded-none text-white placeholder:text-[#52525B]"
                  data-testid="newsletter-email-input"
                />
              </div>
              <Button
                type="submit"
                disabled={status === 'loading'}
                className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-14 font-bold tracking-wide btn-glow whitespace-nowrap"
                data-testid="newsletter-submit-btn"
              >
                {status === 'loading' ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    SUBSCRIBING...
                  </>
                ) : (
                  'GET EXCLUSIVE DEALS'
                )}
              </Button>
            </div>

            {/* Error message */}
            {status === 'error' && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-center justify-center gap-2 text-[#FF3B30] text-sm"
              >
                <AlertCircle className="w-4 h-4" />
                {message}
              </motion.div>
            )}
          </form>
        )}

        {/* Privacy note */}
        <p className="text-xs text-[#52525B] mt-6">
          We respect your privacy. Unsubscribe anytime. No spam, just savings.
        </p>
      </div>
    </motion.div>
  );
};

export default NewsletterSignup;
