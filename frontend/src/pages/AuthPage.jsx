import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { User, Mail, Lock, ArrowRight } from 'lucide-react';
import { SEOHead } from '../components/SEOHead';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { useCustomerAuth } from '../context/CustomerAuthContext';

export const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [form, setForm] = useState({ email: '', password: '', firstName: '', lastName: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, register } = useCustomerAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isLogin) {
        await login(form.email, form.password);
      } else {
        await register(form.email, form.password, form.firstName, form.lastName);
      }
      navigate('/account');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen py-16 px-4" data-testid="auth-page">
      <SEOHead path="/auth" />
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-md mx-auto"
      >
        <div className="bg-[#0A0A0A] border border-white/10">
          <div className="h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500]" />
          <div className="p-8">
            <h1 className="text-2xl font-bold text-white mb-1">
              {isLogin ? 'Sign In' : 'Create Account'}
            </h1>
            <p className="text-sm text-[#A1A1AA] mb-6">
              {isLogin ? 'Access your orders and account settings.' : 'Join Red Pepper Labs for faster checkout.'}
            </p>

            {error && (
              <div className="bg-[#FF3B30]/10 border border-[#FF3B30]/20 p-3 mb-4 text-sm text-[#FF3B30]">{error}</div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {!isLogin && (
                <div className="grid grid-cols-2 gap-3">
                  <Input
                    placeholder="First name"
                    value={form.firstName}
                    onChange={e => setForm(p => ({ ...p, firstName: e.target.value }))}
                    className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                    data-testid="register-firstname"
                  />
                  <Input
                    placeholder="Last name"
                    value={form.lastName}
                    onChange={e => setForm(p => ({ ...p, lastName: e.target.value }))}
                    className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                    data-testid="register-lastname"
                  />
                </div>
              )}
              <Input
                type="email"
                placeholder="Email address"
                value={form.email}
                onChange={e => setForm(p => ({ ...p, email: e.target.value }))}
                className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                data-testid="auth-email"
              />
              <Input
                type="password"
                placeholder="Password"
                value={form.password}
                onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                data-testid="auth-password"
              />
              <Button
                type="submit"
                disabled={loading}
                className="w-full h-11 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none font-semibold"
                data-testid="auth-submit-btn"
              >
                {loading ? 'Please wait...' : isLogin ? 'Sign In' : 'Create Account'}
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </form>

            <div className="mt-6 text-center">
              <button
                onClick={() => { setIsLogin(!isLogin); setError(''); }}
                className="text-sm text-[#A1A1AA] hover:text-[#FF3B30] transition-colors"
                data-testid="auth-toggle-btn"
              >
                {isLogin ? "Don't have an account? Create one" : 'Already have an account? Sign in'}
              </button>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default AuthPage;
