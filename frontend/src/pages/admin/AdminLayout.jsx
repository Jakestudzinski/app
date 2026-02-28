import { useState, useEffect } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { LayoutDashboard, Package, Users, MessageSquare, LogOut, ArrowLeft, Send, Tag, ShoppingCart, Share2, Star, Boxes, Award, Eye, TrendingUp, TrendingDown, Minus, X, PlusCircle, Crown, Handshake, BarChart3 } from 'lucide-react';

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
  const [visitorLog, setVisitorLog] = useState([]);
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
    }
    setShowLog(!showLog);
  };

  const handleLogout = () => {
    logout();
    navigate('/admin');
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
          <a href="/" className="flex items-center gap-2 text-sm text-[#A1A1AA] hover:text-white transition-colors">
            <ArrowLeft className="w-4 h-4" /> Back to Site
          </a>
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
        {/* Top bar with visitor stats */}
        <div className="sticky top-0 z-10 bg-[#0A0A0A]/95 backdrop-blur border-b border-white/10 px-8 py-3 flex items-center justify-end">
          {visitors && (
            <button
              onClick={openLog}
              className="flex items-center gap-4 hover:bg-white/5 px-3 py-1.5 transition-colors cursor-pointer"
              data-testid="visitor-stats-btn"
            >
              <div className="flex items-center gap-1.5">
                <Eye className="w-4 h-4 text-[#007AFF]" />
                <span className="text-xs font-bold text-white">{visitors.totalUnique.toLocaleString()}</span>
                <span className="text-[10px] text-[#52525B]">/</span>
                <span className="text-[10px] text-[#A1A1AA]">{visitors.totalHits?.toLocaleString()}</span>
                <span className="text-[10px] text-[#52525B]">total</span>
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.today}</span>
                <span className="text-[10px] text-[#52525B]">/</span>
                <span className="text-[10px] text-[#A1A1AA]">{visitors.todayHits || 0}</span>
                <span className="text-[10px] text-[#52525B]">today</span>
                <Trend current={visitors.today} previous={visitors.yesterday} />
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.thisWeek}</span>
                <span className="text-[10px] text-[#52525B]">/</span>
                <span className="text-[10px] text-[#A1A1AA]">{visitors.thisWeekHits || 0}</span>
                <span className="text-[10px] text-[#52525B]">week</span>
                <Trend current={visitors.thisWeek} previous={visitors.prevWeek} />
              </div>
              <div className="h-4 w-px bg-white/10" />
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-white font-semibold">{visitors.thisMonth}</span>
                <span className="text-[10px] text-[#52525B]">/</span>
                <span className="text-[10px] text-[#A1A1AA]">{visitors.thisMonthHits || 0}</span>
                <span className="text-[10px] text-[#52525B]">month</span>
                <Trend current={visitors.thisMonth} previous={visitors.prevMonth} />
              </div>
            </button>
          )}
        </div>

        {/* Visitor log popup */}
        {showLog && (
          <div className="fixed inset-0 z-50 flex items-start justify-end pt-16 pr-8" onClick={() => setShowLog(false)}>
            <div
              className="bg-[#0A0A0A] border border-white/10 w-80 max-h-[70vh] overflow-y-auto shadow-2xl"
              onClick={e => e.stopPropagation()}
              data-testid="visitor-log-panel"
            >
              <div className="sticky top-0 bg-[#0A0A0A] border-b border-white/10 px-4 py-3 flex items-center justify-between">
                <h3 className="text-sm font-bold text-white flex items-center gap-2">
                  <Eye className="w-4 h-4 text-[#007AFF]" /> Visitor Log
                </h3>
                <button onClick={() => setShowLog(false)} className="text-[#52525B] hover:text-white">
                  <X className="w-4 h-4" />
                </button>
              </div>
              {visitorLog.length === 0 ? (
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
              )}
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
