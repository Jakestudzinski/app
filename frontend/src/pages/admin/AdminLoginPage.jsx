import { useState } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Lock, AlertTriangle } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

export default function AdminLoginPage() {
  const { login } = useAdminAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(username, password);
    } catch {
      setError('Invalid username or password');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#050505] flex items-center justify-center px-4">
      <div className="w-full max-w-sm" data-testid="admin-login-page">
        <div className="bg-[#0A0A0A] border border-white/10 p-8">
          <div className="h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500] -mt-8 -mx-8 mb-8" />
          <div className="flex items-center justify-center mb-6">
            <div className="w-12 h-12 bg-[#FF3B30]/10 flex items-center justify-center">
              <Lock className="w-6 h-6 text-[#FF3B30]" />
            </div>
          </div>
          <h1 className="text-xl font-bold text-white text-center mb-1">Admin Panel</h1>
          <p className="text-sm text-[#A1A1AA] text-center mb-6">Red Pepper Labs</p>

          {error && (
            <div className="flex items-center gap-2 text-[#FF3B30] text-sm mb-4 p-3 bg-[#FF3B30]/10 border border-[#FF3B30]/20">
              <AlertTriangle className="w-4 h-4" />
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              type="text"
              placeholder="Username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
              data-testid="admin-username-input"
            />
            <Input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="bg-[#1C1C1E] border-white/10 h-11 rounded-none text-white"
              data-testid="admin-password-input"
            />
            <Button
              type="submit"
              disabled={loading}
              className="w-full h-11 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none font-semibold"
              data-testid="admin-login-btn"
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
