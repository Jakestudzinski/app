import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { LayoutDashboard, Package, Users, MessageSquare, LogOut, ArrowLeft, Send, Tag, ShoppingCart, Share2, Star, Boxes, Award } from 'lucide-react';

const navItems = [
  { to: '/admin', icon: LayoutDashboard, label: 'Dashboard', end: true },
  { to: '/admin/orders', icon: Package, label: 'Orders' },
  { to: '/admin/inventory', icon: Boxes, label: 'Inventory' },
  { to: '/admin/abandoned-carts', icon: ShoppingCart, label: 'Abandoned Carts' },
  { to: '/admin/subscribers', icon: Users, label: 'Subscribers' },
  { to: '/admin/email-blast', icon: Send, label: 'Email Blast' },
  { to: '/admin/promo-codes', icon: Tag, label: 'Promo Codes' },
  { to: '/admin/referrals', icon: Share2, label: 'Referrals' },
  { to: '/admin/reviews', icon: Star, label: 'Reviews' },
  { to: '/admin/loyalty', icon: Award, label: 'Loyalty' },
  { to: '/admin/messages', icon: MessageSquare, label: 'Messages' },
];

export default function AdminLayout() {
  const { logout } = useAdminAuth();
  const navigate = useNavigate();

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
      <main className="flex-1 ml-56 p-8">
        <Outlet />
      </main>
    </div>
  );
}
