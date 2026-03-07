import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { usePartnerAuth } from '../context/PartnerAuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { DollarSign, TrendingUp, Users, MousePointerClick, CreditCard, Mail, LogOut, ChevronRight, Flame, Eye, Calendar, History, Copy, Link2, Megaphone, X, MapPin, Lock } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

const PartnerLoginPage = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await onLogin(username, password);
    } catch {
      setError('Invalid credentials');
    }
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center p-4" data-testid="partner-login-page">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 mb-4">
            <Flame className="w-8 h-8 text-[#FF3B30]" />
            <span className="text-xl font-black text-white tracking-tighter">RED PEPPER</span>
          </div>
          <h1 className="text-2xl font-black text-white tracking-tight">Partner Portal</h1>
          <p className="text-xs text-[#52525B] mt-1">Influencer & Affiliate Dashboard</p>
        </div>
        <form onSubmit={handleSubmit} className="space-y-3">
          <Input value={username} onChange={e => setUsername(e.target.value)}
            placeholder="Username" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-11"
            data-testid="partner-username-input" />
          <Input type="password" value={password} onChange={e => setPassword(e.target.value)}
            placeholder="Password" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-11"
            data-testid="partner-password-input" />
          {error && <p className="text-xs text-[#FF3B30]">{error}</p>}
          <Button type="submit" disabled={loading}
            className="w-full bg-gradient-to-r from-[#FF3B30] to-[#FF6B35] hover:from-[#D62F24] hover:to-[#E05A2A] text-white rounded-none h-11 font-bold"
            data-testid="partner-login-btn">
            {loading ? 'Signing in...' : 'SIGN IN'}
          </Button>
        </form>
      </div>
    </div>
  );
};

const StatCard = ({ label, value, sub, icon: Icon, color = '#FF3B30', small }) => (
  <div className={`bg-[#1C1C1E] border border-white/5 p-4 ${small ? 'p-3' : ''}`}>
    <div className="flex items-center gap-2 mb-1">
      <Icon className="w-3.5 h-3.5" style={{ color }} />
      <span className="text-[10px] text-[#52525B] uppercase tracking-wider">{label}</span>
    </div>
    <p className={`font-black text-white ${small ? 'text-lg' : 'text-2xl'}`}>{value}</p>
    {sub && <p className="text-[10px] text-[#52525B] mt-0.5">{sub}</p>}
  </div>
);

const PartnerDashboardContent = () => {
  const navigate = useNavigate();
  const { token, partner, logout } = usePartnerAuth();
  const [data, setData] = useState(null);
  const [buyers, setBuyers] = useState([]);
  const [tab, setTab] = useState('dashboard');
  const [payMethod, setPayMethod] = useState('');
  const [payHandle, setPayHandle] = useState('');
  const [paySaving, setPaySaving] = useState(false);
  const [payMsg, setPayMsg] = useState('');
  const [emailSubject, setEmailSubject] = useState('');
  const [emailMessage, setEmailMessage] = useState('');
  const [emailSending, setEmailSending] = useState(false);
  const [emailMsg, setEmailMsg] = useState('');
  const [showBuyers, setShowBuyers] = useState(false);
  const [urlCopied, setUrlCopied] = useState(false);
  const [broadcastBanner, setBroadcastBanner] = useState(null);
  const [geoStats, setGeoStats] = useState(null);
  const [recentVisitors, setRecentVisitors] = useState([]);
  const [partnerAvgAge, setPartnerAvgAge] = useState(null);
  const [partnerAgeCount, setPartnerAgeCount] = useState(0);
  const [currentPw, setCurrentPw] = useState('');
  const [newPw, setNewPw] = useState('');
  const [confirmPw, setConfirmPw] = useState('');
  const [pwSaving, setPwSaving] = useState(false);
  const [pwMsg, setPwMsg] = useState('');
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const copyPartnerUrl = () => {
    const url = data?.partner?.partnerUrl || `https://redpep.shop/shop?code=${data?.partner?.promoCode}`;
    navigator.clipboard.writeText(url).then(() => {
      setUrlCopied(true);
      setTimeout(() => setUrlCopied(false), 2000);
    });
  };

  useEffect(() => {
    fetch(`${API}/api/partners/dashboard`, { headers }).then(r => r.json()).then(setData).catch(() => {});
    fetch(`${API}/api/partner-banner`).then(r => r.json()).then(b => {
      if (b && b.enabled) setBroadcastBanner(b);
    }).catch(() => {});
    fetch(`${API}/api/visitor-geo-stats`).then(r => r.json()).then(setGeoStats).catch(() => {});
    fetch(`${API}/api/recent-visitors`).then(r => r.json()).then(d => {
      setRecentVisitors(d.visitors || []);
      if (d.averageAge != null) setPartnerAvgAge(d.averageAge);
      if (d.ageCount != null) setPartnerAgeCount(d.ageCount);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    if (data?.partner) {
      setPayMethod(data.partner.paymentMethod || '');
      setPayHandle(data.partner.paymentHandle || '');
    }
  }, [data]);

  const loadBuyers = () => {
    fetch(`${API}/api/partners/buyers`, { headers }).then(r => r.json()).then(d => setBuyers(d.buyers || [])).catch(() => {});
    setShowBuyers(true);
  };

  const savePayment = async () => {
    setPaySaving(true);
    try {
      await fetch(`${API}/api/partners/payment-method`, { method: 'PUT', headers, body: JSON.stringify({ paymentMethod: payMethod, paymentHandle: payHandle }) });
      setPayMsg('Saved!');
      setTimeout(() => setPayMsg(''), 2000);
    } catch { setPayMsg('Error saving'); }
    setPaySaving(false);
  };

  const sendEmail = async () => {
    setEmailSending(true);
    try {
      await fetch(`${API}/api/partners/support-email`, { method: 'POST', headers, body: JSON.stringify({ subject: emailSubject, message: emailMessage }) });
      setEmailMsg('Email sent!');
      setEmailSubject('');
      setEmailMessage('');
      setTimeout(() => setEmailMsg(''), 3000);
    } catch { setEmailMsg('Failed to send'); }
    setEmailSending(false);
  };

  const changePassword = async () => {
    if (newPw !== confirmPw) { setPwMsg('Passwords do not match.'); return; }
    if (newPw.length < 4) { setPwMsg('New password must be at least 4 characters.'); return; }
    setPwSaving(true);
    setPwMsg('');
    try {
      const res = await fetch(`${API}/api/partners/change-password`, { method: 'PUT', headers, body: JSON.stringify({ currentPassword: currentPw, newPassword: newPw }) });
      if (!res.ok) { const d = await res.json(); setPwMsg(d.detail || 'Failed to change password.'); }
      else { setPwMsg('Password changed successfully!'); setCurrentPw(''); setNewPw(''); setConfirmPw(''); }
    } catch { setPwMsg('Error changing password.'); }
    setPwSaving(false);
  };

  if (!data) return <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center"><div className="w-6 h-6 border-2 border-[#FF3B30] border-t-transparent rounded-full animate-spin" /></div>;

  const s = data.stats;
  const rate = (data.partner.commissionRate * 100).toFixed(0);

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white" data-testid="partner-dashboard">
      {/* Header */}
      <div className="bg-[#111] border-b border-white/5 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Flame className="w-6 h-6 text-[#FF3B30]" />
            <div>
              <h1 className="text-base font-black tracking-tight">
                {data.partner.name}
                <span className="ml-2 text-[10px] font-mono bg-[#FF3B30]/20 text-[#FF3B30] px-2 py-0.5">
                  {data.partner.compensationType === 'reward_points'
                    ? `${data.partner.rewardPointsPerPeriod?.toLocaleString() || 0} PTS/PERIOD`
                    : `${rate}% REV SHARE`}
                </span>
              </h1>
              <p className="text-[10px] text-[#52525B] font-mono flex items-center gap-2">
                CODE: <span className="text-[#FFD700]">{data.partner.promoCode}</span>
                <span className="text-[#A1A1AA]">—</span>
                <span className="text-[#A1A1AA]" data-testid="promo-discount-text">
                  Your coupon code currently gives customers {data.partner.promoDiscountType === 'fixed' ? `$${data.partner.promoDiscount || 0}` : `${data.partner.promoDiscount || 0}%`} off orders.
                </span>
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex gap-1">
              {['dashboard', 'buyers', 'payment', 'support'].map(t => (
                <button key={t} onClick={() => { setTab(t); if (t === 'buyers') loadBuyers(); }}
                  className={`px-3 py-1.5 text-[10px] uppercase font-bold tracking-wider transition-all ${tab === t ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                  data-testid={`partner-tab-${t}`}>{t}</button>
              ))}
            </div>
            <button onClick={() => { logout(); navigate('/'); }} className="flex items-center gap-1.5 text-[#A1A1AA] hover:text-[#FF3B30] transition-colors bg-[#1C1C1E] border border-white/10 px-3 py-1.5" data-testid="partner-logout-btn">
              <LogOut className="w-3.5 h-3.5" />
              <span className="text-[10px] font-bold uppercase tracking-wider">Logout</span>
            </button>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-8">
        {/* Broadcast Banner */}
        {broadcastBanner && broadcastBanner.message && (
          <div className={`mb-6 p-4 border flex items-center justify-between ${
            broadcastBanner.type === 'warning' ? 'bg-[#FF9500]/10 border-[#FF9500]/30' :
            broadcastBanner.type === 'success' ? 'bg-[#34C759]/10 border-[#34C759]/30' :
            broadcastBanner.type === 'promo' ? 'bg-[#FFD700]/10 border-[#FFD700]/30' :
            'bg-[#007AFF]/10 border-[#007AFF]/30'
          }`} data-testid="partner-broadcast-banner">
            <div className="flex items-center gap-3">
              <Megaphone className={`w-5 h-5 flex-shrink-0 ${
                broadcastBanner.type === 'warning' ? 'text-[#FF9500]' :
                broadcastBanner.type === 'success' ? 'text-[#34C759]' :
                broadcastBanner.type === 'promo' ? 'text-[#FFD700]' :
                'text-[#007AFF]'
              }`} />
              <p className={`text-sm font-medium ${
                broadcastBanner.type === 'warning' ? 'text-[#FF9500]' :
                broadcastBanner.type === 'success' ? 'text-[#34C759]' :
                broadcastBanner.type === 'promo' ? 'text-[#FFD700]' :
                'text-[#007AFF]'
              }`}>{broadcastBanner.message}</p>
            </div>
            <button onClick={() => setBroadcastBanner(null)} className="text-[#52525B] hover:text-white p-1" data-testid="dismiss-broadcast-btn">
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Partner URL Banner - Big and prominent at top */}
        <div className="mb-6 bg-gradient-to-r from-[#FF3B30]/10 to-[#FF9500]/10 border-2 border-[#FF3B30]/30 p-5" data-testid="partner-url-banner">
          <div className="flex items-center gap-2 mb-2">
            <Link2 className="w-5 h-5 text-[#FF3B30]" />
            <span className="text-xs font-bold text-[#FF3B30] uppercase tracking-wider">Your Personal Referral Link</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex-1 bg-[#0A0A0A] border border-white/10 px-4 py-3 font-mono text-sm text-[#FFD700] overflow-x-auto" data-testid="partner-url-display">
              {data.partner.partnerUrl || `https://redpep.shop/shop?code=${data.partner.promoCode}`}
            </div>
            <Button
              onClick={copyPartnerUrl}
              className={`rounded-none h-11 px-6 font-bold text-sm ${urlCopied ? 'bg-[#34C759] hover:bg-[#34C759]' : 'bg-[#FF3B30] hover:bg-[#D62F24]'} text-white`}
              data-testid="copy-partner-url-btn"
            >
              {urlCopied ? 'Copied!' : <><Copy className="w-4 h-4 mr-1.5" /> Copy</>}
            </Button>
          </div>
          <p className="text-[10px] text-[#A1A1AA] mt-2">Share this link with your audience. When they use it, your promo code is auto-applied at checkout.</p>
        </div>

        {/* Visitor Geo Stats — Today's top states (no numbers) */}
        {geoStats && geoStats.today?.length > 0 && (
          <div className="mb-6 bg-[#111] border border-white/5 p-4" data-testid="partner-geo-stats">
            <div className="flex items-center gap-2 mb-3">
              <MapPin className="w-4 h-4 text-[#34C759]" />
              <span className="text-xs font-bold text-white uppercase tracking-wider">Today's Top Visitor States</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {geoStats.today.map((s, i) => (
                <span key={i} className="text-xs text-[#A1A1AA] bg-[#1C1C1E] border border-white/5 px-3 py-1.5">{s.state}</span>
              ))}
            </div>
          </div>
        )}

        {/* Simplified Live Visitor Feed — location, hits, time (no IPs) */}
        {recentVisitors.length > 0 && (
          <div className="mb-6 bg-[#111] border border-white/5 p-4" data-testid="partner-visitor-feed">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <Eye className="w-4 h-4 text-[#007AFF]" />
                <span className="text-xs font-bold text-white uppercase tracking-wider">Recent Visitors</span>
              </div>
              {partnerAvgAge && (
                <span className="text-[10px] text-[#FF9500] bg-[#FF9500]/10 px-2 py-0.5 font-bold">
                  Avg Age: {partnerAvgAge} ({partnerAgeCount})
                </span>
              )}
            </div>
            <div className="space-y-1 max-h-[240px] overflow-y-auto">
              {recentVisitors.map((v, i) => (
                <div key={i} className="flex items-center justify-between px-3 py-2 bg-[#0A0A0A] border border-white/5">
                  <div className="flex items-center gap-2">
                    <MapPin className="w-3 h-3 text-[#52525B]" />
                    <span className="text-xs text-[#A1A1AA]">
                      {[v.city, v.region].filter(Boolean).join(', ') || 'Unknown'}
                    </span>
                  </div>
                  <div className="flex items-center gap-4">
                    <span className="text-[10px] text-[#52525B]">{v.totalHits} hit{v.totalHits !== 1 ? 's' : ''}</span>
                    <span className="text-[10px] text-[#52525B]">
                      {v.lastVisit ? new Date(v.lastVisit).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true }) : '—'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
        {tab === 'dashboard' && (
          <div className="space-y-6">
            {/* Total Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              <StatCard label="Total Revenue" value={`$${s.totalRevenue.toFixed(2)}`} sub={`${s.totalOrders} orders`} icon={DollarSign} />
              {data.partner.compensationType === 'reward_points' ? (
                <StatCard label="Reward Points" value={`${(data.partner.rewardPointsPerPeriod || 0).toLocaleString()}`} sub="per pay period" icon={TrendingUp} color="#AF52DE" />
              ) : (
                <StatCard label="Total Commission" value={`$${s.totalCommission.toFixed(2)}`} sub={`${rate}% rate`} icon={TrendingUp} color="#34C759" />
              )}
              <StatCard label="Total Clicks" value={s.totalClicks.toLocaleString()} icon={MousePointerClick} color="#FF6B35" />
              <StatCard label="Conversion Rate" value={s.totalClicks > 0 ? `${((s.totalOrders / s.totalClicks) * 100).toFixed(1)}%` : '0%'} sub="clicks to orders" icon={Eye} color="#AF52DE" />
            </div>

            {/* Pay Period Schedule */}
            <div className="bg-[#111] border border-white/5 p-3 flex items-center gap-4">
              <Calendar className="w-4 h-4 text-[#FFD700] flex-shrink-0" />
              <div className="flex items-center gap-4 text-[10px]">
                <span className="text-[#52525B] uppercase tracking-wider font-bold">Pay Periods:</span>
                <span className="text-[#A1A1AA]">1st — 15th</span>
                <span className="text-[#52525B]">|</span>
                <span className="text-[#A1A1AA]">16th — End of Month</span>
                <span className="text-[#52525B]">|</span>
                <span className="text-white font-bold">Current: {s.payPeriod.label}</span>
              </div>
            </div>

            {/* Period Breakdowns */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Today */}
              <div className="bg-[#111] border border-[#FF3B30]/20 p-5">
                <h3 className="text-xs font-bold text-[#FF3B30] uppercase tracking-wider mb-3 flex items-center gap-2"><Flame className="w-3.5 h-3.5" /> Today</h3>
                <div className="grid grid-cols-2 gap-2">
                  <StatCard small label="Revenue" value={`$${s.daily.revenue.toFixed(2)}`} icon={DollarSign} />
                  <StatCard small label="Commission" value={`$${s.daily.commission.toFixed(2)}`} icon={TrendingUp} color="#34C759" />
                  <StatCard small label="Orders" value={s.daily.orders} icon={Users} color="#FF9500" />
                  <StatCard small label="Clicks" value={s.daily.clicks} icon={MousePointerClick} color="#FF6B35" />
                </div>
              </div>

              {/* Pay Period */}
              <div className="bg-[#111] border border-[#FFD700]/20 p-5">
                <h3 className="text-xs font-bold text-[#FFD700] uppercase tracking-wider mb-3 flex items-center gap-2"><CreditCard className="w-3.5 h-3.5" /> Pay Period: {s.payPeriod.label}</h3>
                <div className="grid grid-cols-2 gap-2">
                  <StatCard small label="Revenue" value={`$${s.payPeriod.revenue.toFixed(2)}`} icon={DollarSign} />
                  <StatCard small label="Payout" value={`$${s.payPeriod.commission.toFixed(2)}`} icon={TrendingUp} color="#34C759" />
                  <StatCard small label="Orders" value={s.payPeriod.orders} icon={Users} color="#FF9500" />
                  <StatCard small label="Clicks" value={s.payPeriod.clicks} icon={MousePointerClick} color="#FF6B35" />
                </div>
                <p className="text-[9px] text-[#52525B] mt-2">Pay sent within 2 business days of period end</p>
              </div>

              {/* Monthly */}
              <div className="bg-[#111] border border-[#AF52DE]/20 p-5">
                <h3 className="text-xs font-bold text-[#AF52DE] uppercase tracking-wider mb-3 flex items-center gap-2"><TrendingUp className="w-3.5 h-3.5" /> This Month</h3>
                <div className="grid grid-cols-2 gap-2">
                  <StatCard small label="Revenue" value={`$${s.monthly.revenue.toFixed(2)}`} icon={DollarSign} />
                  <StatCard small label="Commission" value={`$${s.monthly.commission.toFixed(2)}`} icon={TrendingUp} color="#34C759" />
                  <StatCard small label="Orders" value={s.monthly.orders} icon={Users} color="#FF9500" />
                  <StatCard small label="Clicks" value={s.monthly.clicks} icon={MousePointerClick} color="#FF6B35" />
                </div>
              </div>
            </div>

            {/* Payout History */}
            {data.payouts?.length > 0 && (
              <div className="bg-[#111] border border-white/5 p-5">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3">Payout History</h3>
                <div className="space-y-2">
                  {data.payouts.map((p, i) => (
                    <div key={i} className="flex items-center justify-between bg-[#1C1C1E] p-3 text-xs">
                      <span className="text-[#A1A1AA]">{p.periodLabel}</span>
                      <span className="text-[#34C759] font-bold">${p.amount.toFixed(2)}</span>
                      <span className="text-[10px] text-[#34C759] bg-[#34C759]/10 px-2 py-0.5">PAID</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {tab === 'buyers' && (
          <div className="space-y-4" data-testid="partner-buyers-tab">
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">Your Buyers</h2>
            {buyers.length === 0 ? (
              <p className="text-xs text-[#52525B]">No buyers yet. Share your code to start earning!</p>
            ) : (
              <div className="space-y-2">
                {buyers.map((b, i) => (
                  <div key={i} className="bg-[#1C1C1E] border border-white/5 p-4 flex items-center justify-between">
                    <div>
                      <p className="text-sm font-bold text-white">{b.name || 'Customer'}</p>
                      <p className="text-xs text-[#52525B]">{b.email}</p>
                    </div>
                    <div className="flex items-center gap-4 text-xs">
                      <div className="text-center">
                        <p className="text-[#A1A1AA]">{b.orders} orders</p>
                        <p className="text-[#34C759] font-bold">${b.totalSpent.toFixed(2)}</p>
                      </div>
                      <div className="text-center">
                        <p className="text-[10px]" style={{ color: b.tierColor }}>{b.tier}</p>
                        <p className="text-[#FFD700] font-bold">{b.loyaltyPoints.toLocaleString()} pts</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {tab === 'payment' && (
          <div className="max-w-md space-y-6" data-testid="partner-payment-tab">
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">Payment Method</h2>
            <p className="text-xs text-[#52525B]">Choose how you'd like to receive your commission payouts.</p>
            <div className="flex gap-2">
              {[
                { id: 'cashapp', label: 'CashApp', color: '#00D632' },
                { id: 'paypal', label: 'PayPal', color: '#0070BA' },
                { id: 'zelle', label: 'Zelle', color: '#6C1CD3' },
              ].map(m => (
                <button key={m.id} onClick={() => setPayMethod(m.id)}
                  className={`flex-1 py-3 text-xs font-bold uppercase tracking-wider border transition-all ${payMethod === m.id ? 'border-white/30 text-white' : 'border-white/5 text-[#52525B] hover:text-white'}`}
                  style={payMethod === m.id ? { backgroundColor: m.color + '20', borderColor: m.color } : {}}
                  data-testid={`pay-method-${m.id}`}>
                  {m.label}
                </button>
              ))}
            </div>
            <div>
              <label className="text-[10px] text-[#52525B] uppercase tracking-wider">
                {payMethod === 'cashapp' ? 'CashTag (e.g. $YourName)' : payMethod === 'paypal' ? 'PayPal Email' : payMethod === 'zelle' ? 'Zelle Email or Phone' : 'Select a method first'}
              </label>
              <Input value={payHandle} onChange={e => setPayHandle(e.target.value)}
                className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10 mt-1"
                placeholder={payMethod === 'cashapp' ? '$YourCashTag' : payMethod === 'paypal' ? 'email@example.com' : 'email or phone'}
                data-testid="pay-handle-input" />
            </div>
            <Button onClick={savePayment} disabled={!payMethod || !payHandle || paySaving}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-10 font-bold"
              data-testid="save-payment-btn">
              {paySaving ? 'Saving...' : 'Save Payment Method'}
            </Button>
            {payMsg && <p className="text-xs text-[#34C759]">{payMsg}</p>}

            {/* Payment / Deposit History */}
            <div className="border-t border-white/10 pt-6">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3 flex items-center gap-2">
                <History className="w-3.5 h-3.5 text-[#34C759]" /> Deposit History
              </h3>
              {data.payouts?.length > 0 ? (
                <div className="space-y-2">
                  {data.payouts.map((p, i) => (
                    <div key={i} className="flex items-center justify-between bg-[#1C1C1E] border border-white/5 p-3">
                      <div>
                        <p className="text-xs text-white font-bold">{p.periodLabel}</p>
                        <p className="text-[10px] text-[#52525B]">{p.createdAt?.slice(0, 10)}</p>
                        {p.note && <p className="text-[10px] text-[#A1A1AA] italic mt-0.5">{p.note}</p>}
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-[#34C759] font-black">${p.amount?.toFixed(2)}</p>
                        <div className="flex items-center gap-2 justify-end">
                          {p.method && <span className="text-[9px] text-[#AF52DE] uppercase">{p.method}</span>}
                          <span className="text-[9px] text-[#34C759] bg-[#34C759]/10 px-2 py-0.5 uppercase font-bold">Paid</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-[#52525B] text-center py-4">No deposits yet. Payouts are processed at the end of each pay period.</p>
              )}
            </div>

            {/* Change Password */}
            <div className="border-t border-white/10 pt-6">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3 flex items-center gap-2">
                <Lock className="w-3.5 h-3.5 text-[#FF9500]" /> Change Password
              </h3>
              <div className="space-y-3">
                <Input type="password" value={currentPw} onChange={e => setCurrentPw(e.target.value)}
                  placeholder="Current password" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10"
                  data-testid="current-password-input" />
                <Input type="password" value={newPw} onChange={e => setNewPw(e.target.value)}
                  placeholder="New password" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10"
                  data-testid="new-password-input" />
                <Input type="password" value={confirmPw} onChange={e => setConfirmPw(e.target.value)}
                  placeholder="Confirm new password" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10"
                  data-testid="confirm-password-input" />
                <Button onClick={changePassword} disabled={!currentPw || !newPw || !confirmPw || pwSaving}
                  className="bg-[#FF9500] hover:bg-[#E08600] text-white rounded-none h-10 font-bold"
                  data-testid="change-password-btn">
                  {pwSaving ? 'Changing...' : 'Change Password'}
                </Button>
                {pwMsg && <p className={`text-xs ${pwMsg.includes('successfully') ? 'text-[#34C759]' : 'text-[#FF3B30]'}`}>{pwMsg}</p>}
              </div>
            </div>
          </div>
        )}

        {tab === 'support' && (
          <div className="max-w-md space-y-6" data-testid="partner-support-tab">
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">Contact Support</h2>
            <Input value={emailSubject} onChange={e => setEmailSubject(e.target.value)}
              placeholder="Subject" className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10"
              data-testid="support-subject-input" />
            <textarea value={emailMessage} onChange={e => setEmailMessage(e.target.value)}
              placeholder="Your message..." rows={6}
              className="w-full bg-[#1C1C1E] border border-white/10 text-white text-sm p-3 resize-none focus:outline-none focus:border-[#FF3B30]"
              data-testid="support-message-input" />
            <Button onClick={sendEmail} disabled={!emailMessage || emailSending}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-10 font-bold"
              data-testid="send-support-btn">
              <Mail className="w-4 h-4 mr-2" /> {emailSending ? 'Sending...' : 'Send to Support'}
            </Button>
            {emailMsg && <p className="text-xs text-[#34C759]">{emailMsg}</p>}
          </div>
        )}

        {/* Social Media Influencer Tips */}
        <div className="mt-8 bg-[#0A0A0A] border border-[#FFD700]/20 p-6" data-testid="partner-tips-section">
          <h3 className="text-sm font-black text-[#FFD700] uppercase tracking-wider mb-4">
            Social Media Influencer Tips
          </h3>
          <ul className="space-y-3 text-xs text-[#A1A1AA] leading-relaxed">
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Highlight the Benefits:</strong> Emphasize how RedPep products (like peptides for fat loss and energy) transform. Share personal stories or quick results to build trust and urgency.</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Use Your Unique Coupon Code Prominently:</strong> Always include your code (e.g., {data?.partner?.promoCode || 'YOURCODE'} for {data?.partner?.promoDiscountType === 'fixed' ? `$${data?.partner?.promoDiscount || 0}` : `${data?.partner?.promoDiscount || 0}%`} off) in every post, story, and bio link — remind followers it's exclusive to track sales and boost your commissions.</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Create Engaging Content:</strong> Post before/after photos, short video demos, or live Q&A sessions showing product use. Tag @redpeplabs and use hashtags to increase visibility.</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Unique Features:</strong> Not many peptide companies offer rewards, price match, & ships from the U.S.</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Engage Your Audience:</strong> Respond to comments, ask for feedback, and encourage shares. Higher interaction leads to more referrals and repeat buyers.</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-[#FF3B30] mt-0.5 font-bold">&#9679;</span>
              <span><strong className="text-white">Track and Optimize:</strong> Monitor clicks/sales via your affiliate dashboard. Test different posts (e.g., Reels vs. Stories) and refine what converts best for max commissions.</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default function PartnerPage() {
  const { isAuthenticated, login } = usePartnerAuth();

  if (!isAuthenticated) return <PartnerLoginPage onLogin={login} />;
  return <PartnerDashboardContent />;
}
