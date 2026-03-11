import { useState } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Lock, AlertTriangle, ShieldCheck, ArrowLeft } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

export default function AdminLoginPage() {
  const { login, verify2FA } = useAdminAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState('credentials'); // 'credentials' | '2fa'

  const handleCredentials = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const result = await login(username, password);
      if (result?.requires2FA) {
        setStep('2fa');
      }
    } catch {
      setError('Invalid username or password');
    } finally {
      setLoading(false);
    }
  };

  const handle2FA = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await verify2FA(code);
    } catch {
      setError('Invalid or expired verification code');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] flex items-center justify-center px-4">
      <div className="w-full max-w-sm" data-testid="admin-login-page">
        <div className="bg-[#0A0A0A] border border-white/10 p-8">
          <div className="h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500] -mt-8 -mx-8 mb-8" />

          {step === 'credentials' ? (
            <>
              <div className="flex items-center justify-center mb-6">
                <div className="w-12 h-12 bg-[#FF3B30]/10 flex items-center justify-center">
                  <Lock className="w-6 h-6 text-[#FF3B30]" />
                </div>
              </div>
              <h1 className="text-xl font-bold text-white text-center mb-1">Admin Panel</h1>
              <p className="text-sm text-[#A1A1AA] text-center mb-6">Red Pepper Labs</p>

              {error && (
                <div className="flex items-center gap-2 text-[#FF3B30] text-sm mb-4 p-3 bg-[#FF3B30]/10 border border-[#FF3B30]/20">
                  <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                  {error}
                </div>
              )}

              <form onSubmit={handleCredentials} className="space-y-4">
                <Input
                  type="text" placeholder="Username" value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                  data-testid="admin-username-input"
                />
                <Input
                  type="password" placeholder="Password" value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
                  data-testid="admin-password-input"
                />
                <Button type="submit" disabled={loading}
                  className="w-full h-11 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none font-semibold"
                  data-testid="admin-login-btn"
                >
                  {loading ? 'Verifying...' : 'Sign In'}
                </Button>
              </form>
            </>
          ) : (
            <>
              <div className="flex items-center justify-center mb-6">
                <div className="w-12 h-12 bg-[#34C759]/10 flex items-center justify-center">
                  <ShieldCheck className="w-6 h-6 text-[#34C759]" />
                </div>
              </div>
              <h1 className="text-xl font-bold text-white text-center mb-1">Verification Code</h1>
              <p className="text-sm text-[#A1A1AA] text-center mb-6">
                A 6-digit code was sent to the admin email. Enter it below.
              </p>

              {error && (
                <div className="flex items-center gap-2 text-[#FF3B30] text-sm mb-4 p-3 bg-[#FF3B30]/10 border border-[#FF3B30]/20">
                  <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                  {error}
                </div>
              )}

              <form onSubmit={handle2FA} className="space-y-4">
                <Input
                  type="text" placeholder="000000" value={code}
                  onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                  className="bg-[#1C1C1E] border-white/10 h-14 rounded-none text-white text-center text-2xl font-mono tracking-[0.5em]"
                  maxLength={6}
                  autoFocus
                  data-testid="admin-2fa-input"
                />
                <Button type="submit" disabled={loading || code.length !== 6}
                  className="w-full h-11 bg-[#34C759] hover:bg-[#2DB14E] text-white rounded-none font-semibold"
                  data-testid="admin-2fa-submit-btn"
                >
                  {loading ? 'Verifying...' : 'Verify & Login'}
                </Button>
              </form>

              <button
                onClick={() => { setStep('credentials'); setCode(''); setError(''); }}
                className="flex items-center gap-1 text-xs text-[#A1A1AA] hover:text-white mt-4 mx-auto transition-colors"
              >
                <ArrowLeft className="w-3 h-3" /> Back to login
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
