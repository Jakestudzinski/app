import { useState, useEffect } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { LayoutDashboard, Package, Users, MessageSquare, LogOut, Send, Tag, ShoppingCart, Share2, Star, Boxes, Award, Eye, TrendingUp, TrendingDown, Minus, X, PlusCircle, Crown, Handshake, BarChart3, MapPin, Globe, Wifi, Clock, ShieldBan } from 'lucide-react';

const navItems = [
  { to: '/admin', icon: LayoutDashboard, label: 'Dashboard', end: true },
  { to: '/admin/orders', icon: Package, label: 'Orders' },
  { to: '/admin/customers', icon: BarChart3, label: 'Customers' },
  { to: '/admin/inventory', icon: Boxes, label: 'Inventory' },
  { to: '/admin/products', icon: PlusCircle, label: 'Products' },
  { to: '/admin/price-match', icon: Crown, label: 'Price Match' },
  { to: '/admin/partners', icon: Handshake, label: 'Partners' },
  { to: '/admin/abandoned-carts', icon: ShoppingCart, label: 'Abandoned Carts' },
  { to: '/admin/subscribers', icon: Users, label: 'Subscribers' },
  { to: '/admin/email-blast', icon: Send, label: 'Email Blast' },
  { to: '/admin/promo-codes', icon: Tag, label: 'Promo Codes' },
  { to: '/admin/referrals', icon: Share2, label: 'Referrals' },
  { to: '/admin/reviews', icon: Star, label: 'Reviews' },
  { to: '/admin/loyalty', icon: Award, label: 'Loyalty' },
  { to: '/admin/messages', icon: MessageSquare, label: 'Messages' },
  { to: '/admin/seo', icon: BarChart3, label: 'SEO' },
  { to: '/admin/bans', icon: ShieldBan, label: 'Order Bans' },
];

const Trend = ({ current, previous }) => {
  if (!previous || previous === 0) return <Minus className="w-3 h-3 text-[#52525B]" />;
  const pct = Math.round(((current - previous) / previous) * 100);
  if (pct > 0) return <span className="text-[10px] text-[#34C759] flex items-center gap-0.5"><TrendingUp className="w-3 h-3" />+{pct}%</span>;
  if (pct < 0) return <span className="text-[10px] text-[#FF3B30] flex items-center gap-0.5"><TrendingDown className="w-3 h-3" />{pct}%</span>;
  return <Minus className="w-3 h-3 text-[#52525B]" />;
};

export default function AdminLayout() {
  const { token, logout } = useAdminAuth();
  const navigate = useNavigate();
  const [visitors, setVisitors] = useState(null);
  const [showLog, setShowLog] = useState(false);
  const [logTab, setLogTab] = useState('daily'); // 'daily' | 'ips'
  const [visitorLog, setVisitorLog] = useState([]);
  const [visitorIPs, setVisitorIPs] = useState([]);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}` };

  useEffect(() => {
    if (!token) return;
    fetch(`${API}/api/admin/visitors`, { headers })
      .then(r => r.json())
      .then(setVisitors)
      .catch(() => {});
  }, [token]);

  const openLog = () => {
    if (!showLog) {
      fetch(`${API}/api/admin/visitor-log`, { headers })
        .then(r => r.json())
        .then(d => setVisitorLog(d.log || []))
        .catch(() => {});
      fetch(`${API}/api/admin/visitor-ips`, { headers })
        .then(r => r.json())
        .then(d => setVisitorIPs(d.visitors || []))
        .catch(() => {});
    }
    setShowLog(!showLog);
  };

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <div className="min-h-screen bg-[#050505] flex">
      {/* Sidebar */}
      <aside className="w-56 bg-[#0A0A0A] border-r border-white/10 flex flex-col fixed h-full">
        <div className="p-4 border-b border-white/10">
          <div className="flex items-center gap-2">
            <img
              src="https://customer-assets.emergentagent.com/job_774f8a34-1089-4a69-aa72-b77342ba5923/artifacts/k22wgyq4_RedPepperLabs.jpg"
              alt="Logo"
              className="w-8 h-8"
            />
            <div>
              <p className="text-sm font-bold text-white leading-none">Red Pepper Labs</p>
              <p className="text-[10px] text-[#FF3B30]">ADMIN</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 py-4">
          {navItems.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-2.5 text-sm transition-colors ${
                  isActive
                    ? 'text-white bg-[#FF3B30]/10 border-r-2 border-[#FF3B30]'
                    : 'text-[#A1A1AA] hover:text-white hover:bg-white/5'
                }`
              }
            >
              <item.icon className="w-4 h-4" />
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-white/10 space-y-2">
          <button
            onClick={handleLogout}
            className="flex items-center gap-2 text-sm text-[#FF3B30] hover:text-white transition-colors"
            data-testid="admin-logout-btn"
          >
            <LogOut className="w-4 h-4" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 ml-56">
        {/* Top bar with visitor stats: Today, Week, Month, Total */}
        <div className="sticky top-0 z-10 bg-[#0A0A0A]/95 backdrop-blur border-b border-white/10 px-8 py-3 flex items-center justify-end">
          {visitors && (
            <button
              onClick={openLog}
              className="flex items-center gap-4 hover:bg-white/5 px-3 py-1.5 transition-colors cursor-pointer"
              data-testid="visitor-stats-btn"
            >
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.today}</span>
                <span className="text-[10px] text-[#FF3B30] font-bold">today</span>
                <Trend current={visitors.today} previous={visitors.yesterday} />
                {visitors.topStateToday && <span className="text-[9px] text-[#34C759] font-medium">{visitors.topStateToday}</span>}
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.thisWeek}</span>
                <span className="text-[10px] text-[#FF3B30] font-bold">week</span>
                <Trend current={visitors.thisWeek} previous={visitors.prevWeek} />
                {visitors.topStateWeek && <span className="text-[9px] text-[#007AFF] font-medium">{visitors.topStateWeek}</span>}
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.thisMonth}</span>
                <span className="text-[10px] text-[#FF3B30] font-bold">month</span>
                <Trend current={visitors.thisMonth} previous={visitors.prevMonth} />
                {visitors.topStateMonth && <span className="text-[9px] text-[#FF9500] font-medium">{visitors.topStateMonth}</span>}
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <Eye className="w-4 h-4 text-[#007AFF]" />
                <span className="text-xs font-bold text-white">{visitors.totalUnique.toLocaleString()}</span>
                <span className="text-[10px] text-[#FF3B30] font-bold">total</span>
              </div>
            </button>
          )}
        </div>

        {/* Visitor detail panel */}
        {showLog && (
          <div className="fixed inset-0 z-50 flex items-start justify-end pt-16 pr-8" onClick={() => setShowLog(false)}>
            <div
              className="bg-[#0A0A0A] border border-white/10 w-96 max-h-[75vh] overflow-hidden shadow-2xl flex flex-col"
              onClick={e => e.stopPropagation()}
              data-testid="visitor-log-panel"
            >
              <div className="sticky top-0 bg-[#0A0A0A] border-b border-white/10 px-4 py-3">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-sm font-bold text-white flex items-center gap-2">
                    <Eye className="w-4 h-4 text-[#007AFF]" /> Visitor Details
                  </h3>
                  <button onClick={() => setShowLog(false)} className="text-[#52525B] hover:text-white">
                    <X className="w-4 h-4" />
                  </button>
                </div>
                {/* Tabs */}
                <div className="flex gap-1">
                  <button
                    onClick={() => setLogTab('daily')}
                    className={`px-3 py-1 text-[10px] font-bold uppercase tracking-wider ${logTab === 'daily' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                    data-testid="visitor-tab-daily"
                  >Daily Log</button>
                  <button
                    onClick={() => setLogTab('ips')}
                    className={`px-3 py-1 text-[10px] font-bold uppercase tracking-wider ${logTab === 'ips' ? 'bg-[#FF3B30] text-white' : 'text-[#52525B] hover:text-white'}`}
                    data-testid="visitor-tab-ips"
                  >IP Addresses</button>
                </div>
              </div>

              <div className="overflow-y-auto flex-1">
                {logTab === 'daily' ? (
                  visitorLog.length === 0 ? (
                    <p className="text-sm text-[#52525B] p-4">No data yet</p>
                  ) : (
                    <div className="divide-y divide-white/5">
                      {visitorLog.map(entry => (
                        <div key={entry.date} className="px-4 py-2.5 flex items-center justify-between">
                          <span className="text-xs text-[#A1A1AA]">{entry.date}</span>
                          <div className="flex items-center gap-3">
                            <span className="text-xs text-white font-semibold">{entry.uniqueVisitors} unique</span>
                            <span className="text-[10px] text-[#52525B]">{entry.totalHits} hits</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )
                ) : (
                  visitorIPs.length === 0 ? (
                    <p className="text-sm text-[#52525B] p-4">No visitor data yet</p>
                  ) : (
                    <div className="divide-y divide-white/5">
                      {visitorIPs.map(v => (
                        <div key={v.ip} className="px-4 py-3" data-testid={`visitor-ip-${v.ip}`}>
                          <div className="flex items-center justify-between mb-1">
                            <code className="text-xs text-[#FF9500] font-mono">{v.ip}</code>
                            <span className="text-[10px] text-white font-semibold">{v.totalHits} hits</span>
                          </div>
                          {v.geo && (v.geo.city || v.geo.country) ? (
                            <div className="flex items-center gap-1.5 mb-1">
                              <MapPin className="w-3 h-3 text-[#34C759]" />
                              <span className="text-[10px] text-[#A1A1AA]">
                                {[v.geo.city, v.geo.region, v.geo.country].filter(Boolean).join(', ')}
                              </span>
                            </div>
                          ) : (
                            <div className="flex items-center gap-1.5 mb-1">
                              <Globe className="w-3 h-3 text-[#52525B]" />
                              <span className="text-[10px] text-[#52525B]">Location unavailable</span>
                            </div>
                          )}
                          {v.geo?.isp && (
                            <div className="flex items-center gap-1.5 mb-1">
                              <Wifi className="w-3 h-3 text-[#52525B]" />
                              <span className="text-[10px] text-[#52525B]">{v.geo.isp}</span>
                            </div>
                          )}
                          <div className="flex items-center gap-3 text-[10px] text-[#52525B]">
                            <span>{v.daysActive} day{v.daysActive !== 1 ? 's' : ''} active</span>
                            <span>First: {v.firstSeen}</span>
                          </div>
                          {v.lastVisit && (
                            <div className="flex items-center gap-1.5 mt-0.5">
                              <Clock className="w-3 h-3 text-[#52525B]" />
                              <span className="text-[10px] text-[#A1A1AA]">
                                Last visit: {new Date(v.lastVisit).toLocaleString()}
                              </span>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )
                )}
              </div>
            </div>
          </div>
        )}

        <div className="p-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
