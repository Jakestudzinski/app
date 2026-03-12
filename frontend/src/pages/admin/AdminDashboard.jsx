import { useState, useEffect, useRef, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Package, Users, Mail, DollarSign, Clock, Truck, CheckCircle, MessageSquare, TrendingUp, BarChart3, ShoppingCart, Layers, Calendar, CalendarDays, Wallet, ArrowDownRight, ArrowUpRight, Megaphone, Save, X, Search, Globe, MapPin, Activity, ShieldCheck, Wifi, WifiOff, Lock } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

export default function AdminDashboard() {
  const { token } = useAdminAuth();
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [wcBalance, setWcBalance] = useState(null);
  const [banner, setBanner] = useState({ enabled: false, message: '', type: 'info' });
  const [bannerSaving, setBannerSaving] = useState(false);
  const [bannerSaved, setBannerSaved] = useState(false);
  const [custBanner, setCustBanner] = useState({ enabled: false, message: '', type: 'info' });
  const [custBannerSaving, setCustBannerSaving] = useState(false);
  const [custBannerSaved, setCustBannerSaved] = useState(false);
  const [googleClicks, setGoogleClicks] = useState(null);
  const [visitorFeed, setVisitorFeed] = useState([]);
  const [avgAge, setAvgAge] = useState(null);
  const [ageCount, setAgeCount] = useState(0);
  const [feedTab, setFeedTab] = useState('ips');
  const [newVisitorIps, setNewVisitorIps] = useState(new Set());
  const prevVisitorIpsRef = useRef(new Set());
  const [accessCode, setAccessCode] = useState('');
  const [accessCodeEdit, setAccessCodeEdit] = useState('');
  const [accessCodeEnabled, setAccessCodeEnabled] = useState(true);
  const [accessCodeEnabledOrig, setAccessCodeEnabledOrig] = useState(true);
  const [accessCodeSaving, setAccessCodeSaving] = useState(false);
  const [accessCodeMsg, setAccessCodeMsg] = useState('');
  const [wcStatus, setWcStatus] = useState(null); // null=loading, 'ok', 'error'
  const [wcStatusDetail, setWcStatusDetail] = useState('');
  const [stripeStatus, setStripeStatus] = useState(null); // null=loading, 'ok', 'error'
  const [stripeStatusDetail, setStripeStatusDetail] = useState('');
  const [exportStatus, setExportStatus] = useState(null);
  const [pwForm, setPwForm] = useState({ current: '', new: '', confirm: '' });
  const [pwMsg, setPwMsg] = useState('');
  const [pwSaving, setPwSaving] = useState(false);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}` };

  const fetchVisitorFeed = useCallback(() => {
    fetch(`${API}/api/admin/visitor-ips`, { headers }).then(r => r.json()).then(d => {
      const visitors = d.visitors || [];
      const currentIps = new Set(visitors.map(v => v.ip));
      const prevIps = prevVisitorIpsRef.current;
      if (prevIps.size > 0) {
        const fresh = new Set();
        currentIps.forEach(ip => { if (!prevIps.has(ip)) fresh.add(ip); });
        if (fresh.size > 0) setNewVisitorIps(prev => new Set([...prev, ...fresh]));
      }
      prevVisitorIpsRef.current = currentIps;
      setVisitorFeed(visitors);
      if (d.averageAge != null) setAvgAge(d.averageAge);
      if (d.ageCount != null) setAgeCount(d.ageCount);
    }).catch(() => {});
  }, [API, token]);

  useEffect(() => {
    Promise.all([
      fetch(`${API}/api/admin/stats`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/analytics`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/woocommerce/balance`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/partner-banner`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/google-clicks`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/access-code`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/customer-banner`, { headers }).then(r => r.json()),
    ]).then(([s, a, w, b, gc, ac, cb]) => {
      setStats(s);
      setAnalytics(a);
      setWcBalance(w);
      if (b) setBanner({ enabled: b.enabled || false, message: b.message || '', type: b.type || 'info' });
      setGoogleClicks(gc);
      if (ac) { setAccessCode(ac.code || '9876'); setAccessCodeEdit(ac.code || '9876'); setAccessCodeEnabled(ac.enabled !== false); setAccessCodeEnabledOrig(ac.enabled !== false); }
      if (cb) setCustBanner({ enabled: cb.enabled || false, message: cb.message || '', type: cb.type || 'info' });
    });
    // BTC payment connectivity check (replaces WooCommerce check)
    fetch(`${API}/api/btc-price`).then(r => r.json()).then(d => {
      if (d.btcPrice) {
        setWcStatus('ok');
        setWcStatusDetail(`BTC price: $${Number(d.btcPrice).toLocaleString()} — Live feed active`);
      } else {
        setWcStatus('error');
        setWcStatusDetail('Could not fetch BTC price from any API');
      }
    }).catch(() => { setWcStatus('error'); setWcStatusDetail('BTC price endpoint unreachable'); });
    // Stripe payment gateway check
    fetch(`${API}/api/payment/create-intent`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ amount: 1.00 }),
    }).then(r => {
      if (r.ok) {
        setStripeStatus('ok');
        setStripeStatusDetail('Stripe payment gateway connected');
      } else if (r.status === 503) {
        setStripeStatus('error');
        setStripeStatusDetail('Stripe not configured — set PAYMENT_GATEWAY_SECRET or STRIPE keys');
      } else {
        setStripeStatus('error');
        r.json().then(d => setStripeStatusDetail(d.detail || `Gateway error (${r.status})`)).catch(() => setStripeStatusDetail(`Gateway error (${r.status})`));
      }
    }).catch(() => { setStripeStatus('error'); setStripeStatusDetail('Stripe endpoint unreachable'); });
    fetchVisitorFeed();
    const interval = setInterval(fetchVisitorFeed, 30000);
    return () => clearInterval(interval);
  }, [token, fetchVisitorFeed]);

  const saveBanner = async () => {
    setBannerSaving(true);
    await fetch(`${API}/api/admin/partner-banner`, {
      method: 'POST',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify(banner),
    });
    setBannerSaving(false);
    setBannerSaved(true);
    setTimeout(() => setBannerSaved(false), 2000);
  };

  const saveCustBanner = async () => {
    setCustBannerSaving(true);
    await fetch(`${API}/api/admin/customer-banner`, {
      method: 'POST',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify(custBanner),
    });
    setCustBannerSaving(false);
    setCustBannerSaved(true);
    setTimeout(() => setCustBannerSaved(false), 2000);
  };

  const saveAccessCode = async () => {
    if (!accessCodeEdit.trim()) return;
    setAccessCodeSaving(true);
    setAccessCodeMsg('');
    const res = await fetch(`${API}/api/admin/access-code`, {
      method: 'PUT',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: accessCodeEdit.trim(), enabled: accessCodeEnabled }),
    });
    if (res.ok) {
      setAccessCode(accessCodeEdit.trim());
      setAccessCodeEnabledOrig(accessCodeEnabled);
      setAccessCodeMsg('Saved');
      setTimeout(() => setAccessCodeMsg(''), 2000);
    }
    setAccessCodeSaving(false);
  };

  const topStatCards = stats ? [
    { label: 'Shipped', value: stats.shippedOrders, icon: Truck, color: '#34C759', link: '/admin/orders?status=shipped' },
    { label: 'Completed', value: stats.completedOrders, icon: CheckCircle, color: '#007AFF', link: '/admin/orders?status=completed' },
    { label: 'All-time Revenue', value: `$${stats.totalRevenue.toFixed(2)}`, icon: DollarSign, color: '#FF3B30' },
    { label: 'Subscribers', value: stats.totalSubscribers, icon: Users, color: '#AF52DE', link: '/admin/subscribers' },
  ] : [];

  const smallStatCards = stats ? [
    { label: 'New Messages', value: stats.newMessages, icon: MessageSquare, color: '#FF9500', link: '/admin/messages' },
    { label: 'Abandoned Carts', value: stats.abandonedCarts, icon: ShoppingCart, color: '#FF9500', link: '/admin/abandoned-carts' },
  ] : [];

  const revenueCards = stats ? [
    { label: 'Today', value: stats.revenueDay || 0, color: '#34C759' },
    { label: 'This Week', value: stats.revenueWeek || 0, color: '#007AFF' },
    { label: 'This Month', value: stats.revenueMonth || 0, color: '#AF52DE' },
    { label: 'Year to Date', value: stats.revenueYTD || 0, color: '#FF9500' },
  ] : [];

  const TopProductsList = ({ products, emptyText }) => {
    if (!products || products.length === 0) return <p className="text-sm text-[#52525B]">{emptyText}</p>;
    const maxQty = products[0].totalQty;
    return (
      <div className="space-y-3">
        {products.slice(0, 5).map((p) => (
          <div key={p.name}>
            <div className="flex justify-between text-sm mb-1">
              <span className="text-white truncate mr-4">{p.name}</span>
              <span className="text-[#A1A1AA] whitespace-nowrap">{p.totalQty} sold · ${p.totalRevenue.toFixed(0)}</span>
            </div>
            <div className="h-1.5 bg-[#1C1C1E]">
              <div className="h-full bg-gradient-to-r from-[#FF3B30] to-[#FF9500]" style={{ width: `${(p.totalQty / maxQty) * 100}%` }} />
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div data-testid="admin-dashboard">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          {/* WooCommerce Status Light */}
          <div
            className={`flex items-center gap-2 px-3 py-1.5 border text-xs font-bold uppercase tracking-wider cursor-default ${
              wcStatus === 'ok'
                ? 'bg-[#34C759]/10 border-[#34C759]/30 text-[#34C759]'
                : wcStatus === 'error'
                ? 'bg-[#FF3B30]/10 border-[#FF3B30]/30 text-[#FF3B30]'
                : 'bg-[#52525B]/10 border-[#52525B]/30 text-[#52525B]'
            }`}
            title={wcStatusDetail}
            data-testid="wc-status-light"
          >
            {wcStatus === 'ok' ? (
              <><Wifi className="w-3.5 h-3.5" /><span className="w-2 h-2 rounded-full bg-[#34C759] animate-pulse" /> BTC Payments</>
            ) : wcStatus === 'error' ? (
              <><WifiOff className="w-3.5 h-3.5" /><span className="w-2 h-2 rounded-full bg-[#FF3B30] animate-pulse" /> BTC Payments</>
            ) : (
              <><Wifi className="w-3.5 h-3.5 animate-pulse" /> Checking...</>
            )}
          </div>
          {/* Stripe Status Light */}
          <div
            className={`flex items-center gap-2 px-3 py-1.5 border text-xs font-bold uppercase tracking-wider cursor-default ${
              stripeStatus === 'ok'
                ? 'bg-[#34C759]/10 border-[#34C759]/30 text-[#34C759]'
                : stripeStatus === 'error'
                ? 'bg-[#FF3B30]/10 border-[#FF3B30]/30 text-[#FF3B30]'
                : 'bg-[#52525B]/10 border-[#52525B]/30 text-[#52525B]'
            }`}
            title={stripeStatusDetail}
            data-testid="stripe-status-light"
          >
            {stripeStatus === 'ok' ? (
              <><Wifi className="w-3.5 h-3.5" /><span className="w-2 h-2 rounded-full bg-[#34C759] animate-pulse" /> Stripe</>
            ) : stripeStatus === 'error' ? (
              <><WifiOff className="w-3.5 h-3.5" /><span className="w-2 h-2 rounded-full bg-[#FF3B30] animate-pulse" /> Stripe</>
            ) : (
              <><Wifi className="w-3.5 h-3.5 animate-pulse" /> Checking...</>
            )}
          </div>
          {/* Pre-Deploy Backup Button */}
          <button
            onClick={async () => {
              setExportStatus('saving');
              try {
                const res = await fetch(`${API}/api/admin/export-data`, { method: 'POST', headers });
                const d = await res.json();
                if (d.success) {
                  const total = Object.values(d.collections).reduce((a, b) => a + b, 0);
                  setExportStatus(`Backed up ${total} records`);
                } else { setExportStatus('error'); }
              } catch { setExportStatus('error'); }
              setTimeout(() => setExportStatus(null), 4000);
            }}
            className={`flex items-center gap-2 px-3 py-1.5 border text-xs font-bold uppercase tracking-wider transition-colors ${
              exportStatus === 'saving' ? 'bg-[#FF9500]/10 border-[#FF9500]/30 text-[#FF9500]' :
              exportStatus === 'error' ? 'bg-[#FF3B30]/10 border-[#FF3B30]/30 text-[#FF3B30]' :
              exportStatus ? 'bg-[#34C759]/10 border-[#34C759]/30 text-[#34C759]' :
              'bg-[#1C1C1E] border-white/10 text-[#A1A1AA] hover:text-white hover:border-white/20'
            }`}
            data-testid="pre-deploy-backup-btn"
          >
            <Save className="w-3.5 h-3.5" />
            {exportStatus === 'saving' ? 'Saving...' : exportStatus === 'error' ? 'Export Failed' : exportStatus || 'Pre-Deploy Backup'}
          </button>
        </div>
        {/* WooCommerce Payments Overview */}
        {wcBalance && (
          <div className="flex items-center gap-3" data-testid="wc-balance-overview">
            <div className="bg-[#0A0A0A] border border-[#34C759]/30 px-4 py-2.5 flex items-center gap-2.5">
              <Wallet className="w-4 h-4 text-[#34C759]" />
              <div>
                <p className="text-[9px] text-[#52525B] uppercase tracking-wider font-bold">Net Balance</p>
                <p className="text-lg font-black text-[#34C759]">${wcBalance.netBalance?.toFixed(2)}</p>
              </div>
            </div>
            <div className="bg-[#0A0A0A] border border-white/10 px-4 py-2.5 flex items-center gap-2.5">
              <ArrowUpRight className="w-4 h-4 text-[#007AFF]" />
              <div>
                <p className="text-[9px] text-[#52525B] uppercase tracking-wider font-bold">Collected</p>
                <p className="text-lg font-black text-[#007AFF]">${wcBalance.totalCollected?.toFixed(2)}</p>
              </div>
            </div>
            <div className="bg-[#0A0A0A] border border-white/10 px-4 py-2.5 flex items-center gap-2.5">
              <ArrowDownRight className="w-4 h-4 text-[#FF9500]" />
              <div>
                <p className="text-[9px] text-[#52525B] uppercase tracking-wider font-bold">Refunded</p>
                <p className="text-lg font-black text-[#FF9500]">${wcBalance.totalRefunded?.toFixed(2)}</p>
              </div>
            </div>
            {wcBalance.pendingCount > 0 && (
              <div className="bg-[#0A0A0A] border border-[#FF3B30]/30 px-4 py-2.5 flex items-center gap-2.5">
                <Clock className="w-4 h-4 text-[#FF3B30]" />
                <div>
                  <p className="text-[9px] text-[#52525B] uppercase tracking-wider font-bold">Pending ({wcBalance.pendingCount})</p>
                  <p className="text-lg font-black text-[#FF3B30]">${wcBalance.pendingTotal?.toFixed(2)}</p>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {!stats ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : (
        <>
          {/* Top stats row */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            {topStatCards.map(c => {
              const Inner = (
                <div className="bg-[#0A0A0A] border border-white/10 hover:border-white/20 p-5 transition-colors">
                  <div className="flex items-center justify-between mb-3">
                    <c.icon className="w-5 h-5" style={{ color: c.color }} />
                  </div>
                  <p className="text-2xl font-bold text-white">{c.value}</p>
                  <p className="text-xs text-[#A1A1AA] mt-1">{c.label}</p>
                </div>
              );
              return c.link ? <Link key={c.label} to={c.link}>{Inner}</Link> : <div key={c.label}>{Inner}</div>;
            })}
          </div>

          {/* Second row: small cards + Visitor Feed */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-8">
            {/* Left: Messages + Carts stacked */}
            <div className="space-y-4">
              {smallStatCards.map(c => {
                const Inner = (
                  <div className="bg-[#0A0A0A] border border-white/10 hover:border-white/20 p-5 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <c.icon className="w-5 h-5" style={{ color: c.color }} />
                    </div>
                    <p className="text-2xl font-bold text-white">{c.value}</p>
                    <p className="text-xs text-[#A1A1AA] mt-1">{c.label}</p>
                  </div>
                );
                return c.link ? <Link key={c.label} to={c.link}>{Inner}</Link> : <div key={c.label}>{Inner}</div>;
              })}
            </div>

            {/* Right: Live Visitor Feed (spans 2 cols) */}
            <div className="lg:col-span-2 bg-[#0A0A0A] border border-white/10 p-4 flex flex-col" data-testid="visitor-feed-panel">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <Activity className="w-4 h-4 text-[#FF3B30]" />
                  <h3 className="text-sm font-bold text-white uppercase">Live Visitor Feed</h3>
                  <span className="w-2 h-2 rounded-full bg-[#FF3B30] animate-pulse" />
                  {avgAge && (
                    <span className="text-[10px] text-[#FF9500] bg-[#FF9500]/10 px-2 py-0.5 font-bold">
                      Avg Age: {avgAge} ({ageCount} visitors)
                    </span>
                  )}
                </div>
                <div className="flex bg-[#1C1C1E] border border-white/10">
                  <button
                    onClick={() => setFeedTab('ips')}
                    className={`px-3 py-1 text-[10px] font-bold uppercase transition-colors ${feedTab === 'ips' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                    data-testid="feed-tab-ips"
                  >
                    <Globe className="w-3 h-3 inline mr-1" />IP Addresses
                  </button>
                  <button
                    onClick={() => setFeedTab('daily')}
                    className={`px-3 py-1 text-[10px] font-bold uppercase transition-colors ${feedTab === 'daily' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                    data-testid="feed-tab-daily"
                  >
                    <Calendar className="w-3 h-3 inline mr-1" />Daily Log
                  </button>
                </div>
              </div>

              <div className="flex-1 overflow-y-auto max-h-[220px] space-y-1 custom-scrollbar" data-testid="visitor-feed-list">
                {feedTab === 'ips' ? (
                  visitorFeed.length > 0 ? visitorFeed.map((v, i) => {
                    const isNew = newVisitorIps.has(v.ip);
                    return (
                      <div
                        key={v.ip}
                        className={`flex items-center justify-between px-3 py-2 text-xs transition-all duration-1000 ${isNew ? 'visitor-new-flash' : 'bg-[#111]'}`}
                        data-testid={`visitor-row-${i}`}
                        onAnimationEnd={() => {
                          setNewVisitorIps(prev => { const n = new Set(prev); n.delete(v.ip); return n; });
                        }}
                      >
                        <div className="flex items-center gap-2 min-w-0 flex-1">
                          <span className="text-[#A1A1AA] font-mono text-[11px] shrink-0">{v.ip}</span>
                          {v.geo?.region && (
                            <span className="flex items-center gap-1 text-[#52525B] truncate">
                              <MapPin className="w-3 h-3 text-[#FF3B30] shrink-0" />
                              <span className="truncate">{v.geo.city}{v.geo.city && v.geo.region ? ', ' : ''}{v.geo.region}</span>
                            </span>
                          )}
                          {v.dob && (
                            <span className="text-[#FF9500] text-[10px] shrink-0">
                              Age {Math.floor((Date.now() - new Date(v.dob).getTime()) / 31557600000)} | {v.dob}
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-3 shrink-0 ml-2">
                          <span className="text-[#52525B]">{v.totalHits} hit{v.totalHits !== 1 ? 's' : ''}</span>
                          <span className="text-[#52525B]">{v.lastVisit ? new Date(v.lastVisit).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true }) : v.lastSeen}</span>
                        </div>
                      </div>
                    );
                  }) : (
                    <p className="text-xs text-[#52525B] text-center py-6">No visitor data yet</p>
                  )
                ) : (
                  visitorFeed.length > 0 ? (() => {
                    const dailyMap = {};
                    visitorFeed.forEach(v => {
                      const date = v.lastSeen || 'Unknown';
                      if (!dailyMap[date]) dailyMap[date] = { count: 0, hits: 0 };
                      dailyMap[date].count++;
                      dailyMap[date].hits += v.totalHits || 1;
                    });
                    return Object.entries(dailyMap).sort((a, b) => b[0].localeCompare(a[0])).map(([date, d]) => (
                      <div key={date} className="flex items-center justify-between px-3 py-2 text-xs bg-[#111]">
                        <span className="text-[#A1A1AA] font-mono">{date}</span>
                        <div className="flex items-center gap-4">
                          <span className="text-white font-bold">{d.count} unique</span>
                          <span className="text-[#FF3B30] font-bold">{d.hits} hits</span>
                        </div>
                      </div>
                    ));
                  })() : (
                    <p className="text-xs text-[#52525B] text-center py-6">No daily data yet</p>
                  )
                )}
              </div>
              <div className="flex items-center justify-between mt-2 pt-2 border-t border-white/5">
                <span className="text-[10px] text-[#52525B]">Total: {visitorFeed.length} unique IPs</span>
                <span className="text-[10px] text-[#52525B]">Auto-refresh: 30s</span>
              </div>
            </div>
          </div>

          {/* Revenue breakdown */}
          <div className="mb-8" data-testid="revenue-breakdown">
            <div className="flex items-center gap-2 mb-4">
              <DollarSign className="w-4 h-4 text-[#34C759]" />
              <h3 className="text-sm font-bold text-white uppercase">Revenue Breakdown</h3>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {revenueCards.map(c => (
                <div key={c.label} className="bg-[#0A0A0A] border border-white/10 p-5" data-testid={`revenue-${c.label.toLowerCase().replace(/\s/g, '-')}`}>
                  <p className="text-xs text-[#52525B] uppercase tracking-wider mb-2">{c.label}</p>
                  <p className="text-2xl font-black" style={{ color: c.color }}>${c.value.toFixed(2)}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Customer Broadcast Banner */}
          <div className="mb-8 bg-[#0A0A0A] border border-white/10 p-5" data-testid="customer-banner-admin">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Users className="w-4 h-4 text-[#007AFF]" />
                <h3 className="text-sm font-bold text-white uppercase">Customer Broadcast Banner</h3>
                <span className="text-[9px] text-[#52525B] bg-[#1C1C1E] px-2 py-0.5">Shown on Shop page</span>
              </div>
              <label className="flex items-center gap-2 cursor-pointer">
                <span className="text-[10px] text-[#52525B] uppercase">{custBanner.enabled ? 'Active' : 'Off'}</span>
                <button
                  onClick={() => setCustBanner(b => ({ ...b, enabled: !b.enabled }))}
                  className={`w-10 h-5 rounded-full transition-colors relative ${custBanner.enabled ? 'bg-[#34C759]' : 'bg-[#333]'}`}
                  data-testid="customer-banner-toggle"
                >
                  <span className={`absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform ${custBanner.enabled ? 'left-5.5 translate-x-1' : 'left-0.5'}`} />
                </button>
              </label>
            </div>
            <div className="flex gap-3 items-end">
              <div className="flex-1">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Message</label>
                <Input
                  value={custBanner.message}
                  onChange={e => setCustBanner(b => ({ ...b, message: e.target.value }))}
                  placeholder="e.g., Free shipping on orders over $150! Limited time offer."
                  className="bg-[#1C1C1E] border-white/10 text-white h-9 text-sm rounded-none"
                  data-testid="customer-banner-message-input"
                />
              </div>
              <div className="w-32">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Type</label>
                <select
                  value={custBanner.type}
                  onChange={e => setCustBanner(b => ({ ...b, type: e.target.value }))}
                  className="w-full bg-[#1C1C1E] border border-white/10 text-white h-9 text-sm px-2"
                  data-testid="customer-banner-type-select"
                >
                  <option value="info">Info</option>
                  <option value="warning">Warning</option>
                  <option value="success">Success</option>
                  <option value="promo">Promo</option>
                </select>
              </div>
              <Button
                onClick={saveCustBanner}
                disabled={custBannerSaving}
                className={`rounded-none h-9 px-4 text-sm font-bold ${custBannerSaved ? 'bg-[#34C759] hover:bg-[#34C759]' : 'bg-[#007AFF] hover:bg-[#0066CC]'} text-white`}
                data-testid="customer-banner-save-btn"
              >
                {custBannerSaved ? <><CheckCircle className="w-3.5 h-3.5 mr-1" /> Saved</> : <><Save className="w-3.5 h-3.5 mr-1" /> Save</>}
              </Button>
            </div>
            {custBanner.enabled && custBanner.message && (
              <div className={`mt-3 p-3 border text-sm ${
                custBanner.type === 'warning' ? 'bg-[#FF9500]/10 border-[#FF9500]/30 text-[#FF9500]' :
                custBanner.type === 'success' ? 'bg-[#34C759]/10 border-[#34C759]/30 text-[#34C759]' :
                custBanner.type === 'promo' ? 'bg-[#FFD700]/10 border-[#FFD700]/30 text-[#FFD700]' :
                'bg-[#007AFF]/10 border-[#007AFF]/30 text-[#007AFF]'
              }`} data-testid="customer-banner-preview">
                <p className="text-[10px] text-[#52525B] mb-1">Preview (as customers will see it):</p>
                {custBanner.message}
              </div>
            )}
          </div>

          {/* Partner Broadcast Banner */}
          <div className="mb-8 bg-[#0A0A0A] border border-white/10 p-5" data-testid="partner-banner-admin">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Megaphone className="w-4 h-4 text-[#FF9500]" />
                <h3 className="text-sm font-bold text-white uppercase">Partner Broadcast Banner</h3>
              </div>
              <label className="flex items-center gap-2 cursor-pointer">
                <span className="text-[10px] text-[#52525B] uppercase">{banner.enabled ? 'Active' : 'Off'}</span>
                <button
                  onClick={() => setBanner(b => ({ ...b, enabled: !b.enabled }))}
                  className={`w-10 h-5 rounded-full transition-colors relative ${banner.enabled ? 'bg-[#34C759]' : 'bg-[#333]'}`}
                  data-testid="banner-toggle"
                >
                  <span className={`absolute top-0.5 w-4 h-4 bg-white rounded-full transition-transform ${banner.enabled ? 'left-5.5 translate-x-1' : 'left-0.5'}`} />
                </button>
              </label>
            </div>
            <div className="flex gap-3 items-end">
              <div className="flex-1">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Message</label>
                <Input
                  value={banner.message}
                  onChange={e => setBanner(b => ({ ...b, message: e.target.value }))}
                  placeholder="e.g., New commission rates starting next month!"
                  className="bg-[#1C1C1E] border-white/10 text-white h-9 text-sm rounded-none"
                  data-testid="banner-message-input"
                />
              </div>
              <div className="w-32">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Type</label>
                <select
                  value={banner.type}
                  onChange={e => setBanner(b => ({ ...b, type: e.target.value }))}
                  className="w-full bg-[#1C1C1E] border border-white/10 text-white h-9 text-sm px-2"
                  data-testid="banner-type-select"
                >
                  <option value="info">Info</option>
                  <option value="warning">Warning</option>
                  <option value="success">Success</option>
                  <option value="promo">Promo</option>
                </select>
              </div>
              <Button
                onClick={saveBanner}
                disabled={bannerSaving}
                className={`rounded-none h-9 px-4 text-sm font-bold ${bannerSaved ? 'bg-[#34C759] hover:bg-[#34C759]' : 'bg-[#FF3B30] hover:bg-[#D62F24]'} text-white`}
                data-testid="banner-save-btn"
              >
                {bannerSaved ? <><CheckCircle className="w-3.5 h-3.5 mr-1" /> Saved</> : <><Save className="w-3.5 h-3.5 mr-1" /> Save</>}
              </Button>
            </div>
            {banner.enabled && banner.message && (
              <div className={`mt-3 p-3 border text-sm ${
                banner.type === 'warning' ? 'bg-[#FF9500]/10 border-[#FF9500]/30 text-[#FF9500]' :
                banner.type === 'success' ? 'bg-[#34C759]/10 border-[#34C759]/30 text-[#34C759]' :
                banner.type === 'promo' ? 'bg-[#FFD700]/10 border-[#FFD700]/30 text-[#FFD700]' :
                'bg-[#007AFF]/10 border-[#007AFF]/30 text-[#007AFF]'
              }`} data-testid="banner-preview">
                <p className="text-[10px] text-[#52525B] mb-1">Preview (as partners will see it):</p>
                {banner.message}
              </div>
            )}
          </div>

          {/* Site Access Code */}
          <div className="mb-8 bg-[#0A0A0A] border border-white/10 p-5" data-testid="access-code-admin">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-[#FF9500]/20 flex items-center justify-center">
                  <ShieldCheck className="w-4 h-4 text-[#FF9500]" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white uppercase">Site Access Code</h3>
                  <p className="text-[10px] text-[#52525B]">Required on the age verification page to enter the site</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setAccessCodeEnabled(!accessCodeEnabled)}
                  className={`relative w-10 h-5 rounded-full transition-colors ${accessCodeEnabled ? 'bg-[#34C759]' : 'bg-[#52525B]'}`}
                  data-testid="access-code-toggle"
                >
                  <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-transform ${accessCodeEnabled ? 'translate-x-5' : 'translate-x-0.5'}`} />
                </button>
                <span className="text-[10px] text-[#A1A1AA] w-6">{accessCodeEnabled ? 'ON' : 'OFF'}</span>
                <Input
                  value={accessCodeEdit}
                  onChange={e => setAccessCodeEdit(e.target.value)}
                  disabled={!accessCodeEnabled}
                  className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-9 w-32 text-center font-mono tracking-wider disabled:opacity-40"
                  data-testid="access-code-input-admin"
                />
                <Button
                  onClick={saveAccessCode}
                  disabled={accessCodeSaving || (accessCodeEdit === accessCode && accessCodeEnabled === accessCodeEnabledOrig)}
                  className={`rounded-none h-9 px-4 text-sm font-bold ${accessCodeMsg ? 'bg-[#34C759] hover:bg-[#34C759]' : 'bg-[#FF3B30] hover:bg-[#D62F24]'} text-white`}
                  data-testid="save-access-code-btn"
                >
                  {accessCodeMsg || (accessCodeSaving ? 'Saving...' : 'Save')}
                </Button>
              </div>
            </div>
          </div>

          {/* Change Admin Password */}
          <div className="mb-8 bg-[#0A0A0A] border border-white/10 p-5" data-testid="change-password-section">
            <div className="flex items-center gap-2 mb-4">
              <Lock className="w-4 h-4 text-[#FF3B30]" />
              <h3 className="text-sm font-bold text-white uppercase">Change Admin Password</h3>
            </div>
            <div className="flex gap-3 items-end">
              <div className="flex-1">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Current Password</label>
                <Input type="password" value={pwForm.current} onChange={e => setPwForm(f => ({ ...f, current: e.target.value }))}
                  className="bg-[#1C1C1E] border-white/10 text-white h-9 text-sm rounded-none" data-testid="current-pw-input" />
              </div>
              <div className="flex-1">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">New Password</label>
                <Input type="password" value={pwForm.new} onChange={e => setPwForm(f => ({ ...f, new: e.target.value }))}
                  className="bg-[#1C1C1E] border-white/10 text-white h-9 text-sm rounded-none" data-testid="new-pw-input" />
              </div>
              <div className="flex-1">
                <label className="text-[10px] text-[#52525B] uppercase block mb-1">Confirm New</label>
                <Input type="password" value={pwForm.confirm} onChange={e => setPwForm(f => ({ ...f, confirm: e.target.value }))}
                  className="bg-[#1C1C1E] border-white/10 text-white h-9 text-sm rounded-none" data-testid="confirm-pw-input" />
              </div>
              <Button
                onClick={async () => {
                  if (pwForm.new !== pwForm.confirm) { setPwMsg('Passwords do not match'); return; }
                  if (pwForm.new.length < 8) { setPwMsg('Min 8 characters'); return; }
                  setPwSaving(true); setPwMsg('');
                  try {
                    const res = await fetch(`${API}/api/admin/change-password`, {
                      method: 'POST', headers: { ...headers, 'Content-Type': 'application/json' },
                      body: JSON.stringify({ currentPassword: pwForm.current, newPassword: pwForm.new }),
                    });
                    const d = await res.json();
                    if (res.ok) { setPwMsg('Updated!'); setPwForm({ current: '', new: '', confirm: '' }); }
                    else { setPwMsg(d.detail || 'Error'); }
                  } catch { setPwMsg('Network error'); }
                  setPwSaving(false);
                  setTimeout(() => setPwMsg(''), 3000);
                }}
                disabled={pwSaving || !pwForm.current || !pwForm.new || !pwForm.confirm}
                className={`rounded-none h-9 px-4 text-sm font-bold ${pwMsg === 'Updated!' ? 'bg-[#34C759] hover:bg-[#34C759]' : 'bg-[#FF3B30] hover:bg-[#D62F24]'} text-white`}
                data-testid="change-pw-btn"
              >
                {pwMsg || (pwSaving ? 'Saving...' : 'Update')}
              </Button>
            </div>
          </div>

          {/* Google Clicks Tracker */}
          {googleClicks && (
            <div className="mb-8 bg-[#0A0A0A] border border-white/10 p-5" data-testid="google-clicks-widget">
              <div className="flex items-center gap-2 mb-4">
                <Search className="w-4 h-4 text-[#4285F4]" />
                <h3 className="text-sm font-bold text-white uppercase">Google Clicks</h3>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-4">
                <div className="bg-[#1C1C1E] p-4">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">Today</p>
                  <p className="text-2xl font-black text-[#4285F4]">{googleClicks.today || 0}</p>
                </div>
                <div className="bg-[#1C1C1E] p-4">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">This Month</p>
                  <p className="text-2xl font-black text-[#34A853]">{googleClicks.month || 0}</p>
                </div>
                <div className="bg-[#1C1C1E] p-4">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">Days Tracked</p>
                  <p className="text-2xl font-black text-[#FBBC05]">{googleClicks.daily?.length || 0}</p>
                </div>
              </div>
              {googleClicks.daily?.length > 0 && (
                <div>
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Daily Breakdown</p>
                  <div className="space-y-1 max-h-40 overflow-y-auto">
                    {googleClicks.daily.map(d => (
                      <div key={d.date} className="flex items-center justify-between bg-[#1C1C1E] px-3 py-2 text-xs">
                        <span className="text-[#A1A1AA]">{d.date}</span>
                        <span className="text-[#4285F4] font-bold">{d.clicks} click{d.clicks !== 1 ? 's' : ''}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Analytics section */}
          {analytics && (
            <div className="grid md:grid-cols-2 gap-6">
              {/* Top Single Vials */}
              <div className="bg-[#0A0A0A] border border-white/10 p-5" data-testid="top-single-products-widget">
                <div className="flex items-center gap-2 mb-4">
                  <BarChart3 className="w-4 h-4 text-[#FF3B30]" />
                  <h3 className="text-sm font-bold text-white uppercase">Top Single Vials</h3>
                </div>
                <TopProductsList products={analytics.topSingleProducts} emptyText="No single vial sales yet" />
              </div>

              {/* Top Bulk Products */}
              <div className="bg-[#0A0A0A] border border-white/10 p-5" data-testid="top-bulk-products-widget">
                <div className="flex items-center gap-2 mb-4">
                  <Layers className="w-4 h-4 text-[#AF52DE]" />
                  <h3 className="text-sm font-bold text-white uppercase">Top Bulk Orders</h3>
                </div>
                <TopProductsList products={analytics.topBulkProducts} emptyText="No bulk sales yet" />
              </div>

              {/* Order trends */}
              <div className="bg-[#0A0A0A] border border-white/10 p-5" data-testid="order-trends-widget">
                <div className="flex items-center gap-2 mb-4">
                  <TrendingUp className="w-4 h-4 text-[#34C759]" />
                  <h3 className="text-sm font-bold text-white uppercase">Recent Orders</h3>
                </div>
                {analytics.dailyStats.length === 0 ? (
                  <p className="text-sm text-[#52525B]">No recent orders</p>
                ) : (
                  <div className="space-y-2">
                    {analytics.dailyStats.slice(-7).map(d => (
                      <div key={d.date} className="flex items-center justify-between text-sm">
                        <span className="text-[#A1A1AA]">{d.date}</span>
                        <div className="flex gap-4">
                          <span className="text-white">{d.count} order{d.count !== 1 ? 's' : ''}</span>
                          <span className="text-[#34C759] font-semibold">${d.revenue.toFixed(2)}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Status breakdown */}
              <div className="bg-[#0A0A0A] border border-white/10 p-5" data-testid="status-breakdown-widget">
                <h3 className="text-sm font-bold text-white uppercase mb-4">Order Status Breakdown</h3>
                <div className="flex gap-4 flex-wrap">
                  {Object.entries(analytics.statusBreakdown).map(([status, count]) => (
                    <div key={status} className="bg-[#1C1C1E] px-4 py-3 min-w-[120px]">
                      <p className="text-xl font-bold text-white">{count}</p>
                      <p className="text-xs text-[#A1A1AA] capitalize">{status}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
