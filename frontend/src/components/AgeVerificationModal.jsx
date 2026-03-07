import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, ShieldCheck, Lock } from 'lucide-react';
import { Checkbox } from './ui/checkbox';
import { Button } from './ui/button';
import { Input } from './ui/input';

const API = process.env.REACT_APP_BACKEND_URL;

const DISCLAIMER_TEXT = `Red Pepper Labs operates solely as a chemical research supplier and is not a compounding pharmacy or chemical compounding facility as defined under Section 503A of the Federal Food, Drug, and Cosmetic Act. Additionally, Red Pepper Labs is not classified as an outsourcing facility under Section 503B of the same Act.

The statements made on this website have not been evaluated by the U.S. Food and Drug Administration (FDA). Products sold by Red Pepper Labs are not intended to diagnose, treat, cure, or prevent any disease.`;

const TERMS_TEXT = `By placing an order on Red Pepper Labs you agree to the following terms.

RESEARCH USE ONLY
All products sold by Red Pepper Labs are intended strictly for in-vitro research and laboratory use only. They are not intended for human or animal consumption, therapeutic use, or any clinical application. You must be a qualified researcher or industry professional to purchase.

ELIGIBILITY
You must be 21 years or older to place an order. By completing a purchase you confirm you are a legal adult and that purchasing research compounds is lawful in your jurisdiction.

ORDERS & PRICING
Prices are listed in USD. Bulk pricing applies automatically at 10 or more units of the same product. We reserve the right to cancel or refuse any order at our discretion.

ACCURACY OF INFORMATION
We make every effort to ensure product descriptions, concentrations, and batch data are accurate. However, we do not warrant that content is error-free. Always verify specifications against your own analytical standards.

LIMITATION OF LIABILITY
Red Pepper Labs is not liable for any direct, indirect, incidental, or consequential damages arising from the use or misuse of products. All risk of use lies solely with the purchaser.

GOVERNING LAW
These terms are governed by the laws of the State of Florida, USA. Any disputes shall be resolved in the courts of Florida, USA.

CHANGES TO TERMS
We may update these terms at any time. Continued use of the site constitutes acceptance of the updated terms.`;

function getAge(dob) {
  const today = new Date();
  const birth = new Date(dob);
  if (isNaN(birth.getTime())) return null;
  let age = today.getFullYear() - birth.getFullYear();
  const m = today.getMonth() - birth.getMonth();
  if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--;
  return age;
}

export const AgeVerificationModal = ({ onVerified }) => {
  const [dob, setDob] = useState('');
  const [agreedToTerms, setAgreedToTerms] = useState(false);
  const [accessCode, setAccessCode] = useState('');
  const [correctCode, setCorrectCode] = useState('');
  const [codeEnabled, setCodeEnabled] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch(`${API}/api/access-code`)
      .then(r => r.json())
      .then(d => {
        setCorrectCode(d.code || '9876');
        setCodeEnabled(d.enabled !== false);
      })
      .catch(() => { setCorrectCode('9876'); setCodeEnabled(true); });
  }, []);

  const handleEnter = () => {
    if (codeEnabled) {
      if (!accessCode.trim()) { setError('Please enter the access code'); return; }
      if (accessCode.trim() !== correctCode) { setError('Invalid access code'); return; }
    }
    if (!dob) { setError('Please enter your date of birth'); return; }
    const age = getAge(dob);
    if (age === null) { setError('Please enter a valid date of birth'); return; }
    if (age < 21) { setError('You must be 21 or older to enter this site'); return; }
    if (!agreedToTerms) { setError('You must agree to the terms and conditions'); return; }

    localStorage.setItem('redpep_age_verified', 'true');
    localStorage.setItem('redpep_dob', dob);
    onVerified();
  };

  const handleExit = () => { window.location.href = 'https://google.com'; };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-[100] flex items-center justify-center age-modal-backdrop overflow-y-auto py-8"
        data-testid="age-verification-modal"
      >
        <div className="absolute inset-0 grid-pattern opacity-30" />

        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
          className="relative w-full max-w-2xl mx-4 bg-[#0A0A0A] border border-white/10 p-8 md:p-10 my-auto"
        >
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500]" />

          {/* Logo */}
          <div className="flex justify-center mb-5">
            <img
              src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
              alt="Red Pepper Labs"
              className="h-20 w-20 object-contain"
            />
          </div>

          {/* Legal Disclaimer */}
          <div className="bg-[#FF3B30]/5 border-l-4 border-[#FF3B30] p-4 mb-5">
            <p className="text-xs text-[#D4D4D8] leading-relaxed whitespace-pre-line">
              {DISCLAIMER_TEXT}
            </p>
          </div>

          {/* Warning badge */}
          <div className="flex items-center justify-center gap-2 mb-3">
            <ShieldCheck className="w-5 h-5 text-[#FF3B30]" />
            <span className="text-sm font-semibold tracking-widest uppercase text-[#A1A1AA]">
              Age Verification Required
            </span>
          </div>

          <h2 className="text-2xl md:text-3xl font-bold text-center text-white mb-1">
            You must be 21+ to enter
          </h2>
          <p className="text-[#A1A1AA] text-center mb-5 text-sm">
            All products are for research purposes only
          </p>

          {/* Terms scroll box */}
          <div className="bg-[#050505] border border-white/5 p-4 mb-5 max-h-36 overflow-y-auto">
            <pre className="text-xs text-[#A1A1AA] whitespace-pre-wrap font-sans leading-relaxed">
              {TERMS_TEXT}
            </pre>
          </div>

          {/* Access Code — only if enabled */}
          {codeEnabled && (
            <div className="mb-4">
              <label className="block text-sm font-medium text-[#A1A1AA] mb-2 flex items-center gap-2">
                <Lock className="w-4 h-4 text-[#FF3B30]" /> Access Code
              </label>
              <Input
                type="text"
                value={accessCode}
                onChange={e => { setAccessCode(e.target.value); setError(''); }}
                placeholder="Enter access code"
                className="w-full bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white text-center text-lg tracking-[0.3em] font-mono"
                data-testid="access-code-input"
              />
            </div>
          )}

          {/* Date of Birth */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
              Date of Birth
            </label>
            <Input
              type="date"
              value={dob}
              onChange={e => { setDob(e.target.value); setError(''); }}
              max={new Date().toISOString().split('T')[0]}
              className="w-full bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white [color-scheme:dark]"
              data-testid="dob-input"
            />
            <p className="text-[10px] text-[#FF9500] mt-1.5">
              Your date of birth will be cross-referenced at checkout to ensure validity and prevent fraudulent orders.
            </p>
          </div>

          {/* Checkbox */}
          <div className="flex items-start gap-3 mb-5">
            <Checkbox
              id="terms"
              checked={agreedToTerms}
              onCheckedChange={setAgreedToTerms}
              className="mt-0.5 border-white/20 data-[state=checked]:bg-[#FF3B30] data-[state=checked]:border-[#FF3B30] rounded-none"
              data-testid="terms-checkbox"
            />
            <label
              htmlFor="terms"
              className="text-sm text-[#A1A1AA] cursor-pointer leading-relaxed"
            >
              I confirm that I am 21 years of age or older, I am a qualified researcher,
              and I agree to the Terms & Conditions. I understand all products are for
              research use only and not for human consumption.
            </label>
          </div>

          {/* Error message */}
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex items-center gap-2 text-[#FF3B30] text-sm mb-4 p-3 bg-[#FF3B30]/10 border border-[#FF3B30]/20"
            >
              <AlertTriangle className="w-4 h-4" />
              {error}
            </motion.div>
          )}

          {/* Buttons */}
          <div className="flex gap-4">
            <Button
              onClick={handleExit}
              variant="outline"
              className="flex-1 h-12 rounded-none border-white/20 hover:border-white/40 hover:bg-white/5"
              data-testid="exit-btn"
            >
              EXIT
            </Button>
            <Button
              onClick={handleEnter}
              className="flex-1 h-12 rounded-none bg-[#FF3B30] hover:bg-[#D62F24] text-white font-bold tracking-wide btn-glow"
              data-testid="enter-site-btn"
            >
              I AM 21+ — ENTER
            </Button>
          </div>

          <p className="text-xs text-[#52525B] text-center mt-5">
            By entering, you agree to our Terms of Service and Privacy Policy.
            All products are for research use only.
          </p>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
};

export default AgeVerificationModal;
