import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Package, Users, Mail, DollarSign, Clock, Truck, CheckCircle, MessageSquare } from 'lucide-react';

export default function AdminDashboard() {
  const { token } = useAdminAuth();
  const [stats, setStats] = useState(null);
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    fetch(`${API}/api/admin/stats`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.json())
      .then(setStats)
      .catch(console.error);
  }, [token, API]);

  const cards = stats ? [
    { label: 'Total Orders', value: stats.totalOrders, icon: Package, color: '#FF3B30', link: '/admin/orders' },
    { label: 'Pending', value: stats.pendingOrders, icon: Clock, color: '#FF9500', link: '/admin/orders?status=pending' },
    { label: 'Shipped', value: stats.shippedOrders, icon: Truck, color: '#34C759', link: '/admin/orders?status=shipped' },
    { label: 'Completed', value: stats.completedOrders, icon: CheckCircle, color: '#007AFF', link: '/admin/orders?status=completed' },
    { label: 'Revenue', value: `$${stats.totalRevenue.toFixed(2)}`, icon: DollarSign, color: '#FF3B30' },
    { label: 'Subscribers', value: stats.totalSubscribers, icon: Users, color: '#AF52DE', link: '/admin/subscribers' },
    { label: 'New Messages', value: stats.newMessages, icon: MessageSquare, color: '#FF9500', link: '/admin/messages' },
  ] : [];

  return (
    <div data-testid="admin-dashboard">
      <h1 className="text-2xl font-bold text-white mb-6">Dashboard</h1>
      {!stats ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {cards.map(c => {
            const Inner = (
              <div key={c.label} className="bg-[#0A0A0A] border border-white/10 hover:border-white/20 p-5 transition-colors">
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
      )}
    </div>
  );
}
