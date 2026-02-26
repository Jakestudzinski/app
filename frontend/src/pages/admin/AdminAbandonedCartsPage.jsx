import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { ShoppingCart, Mail, Trash2, Send, RefreshCw, DollarSign, Clock } from 'lucide-react';
import { Button } from '../../components/ui/button';

export default function AdminAbandonedCartsPage() {
  const { token } = useAdminAuth();
  const [data, setData] = useState({ count: 0, totalValue: 0, carts: [] });
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState('');
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchCarts = () => {
    setLoading(true);
    fetch(`${API}/api/admin/abandoned-carts`, { headers })
      .then(r => r.json())
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchCarts(); }, [token]);

  const sendReminder = async (cartId) => {
    setActionLoading(cartId);
    const res = await fetch(`${API}/api/admin/abandoned-carts/${cartId}/send-reminder`, {
      method: 'POST', headers,
    });
    if (res.ok) {
      alert('Reminder sent!');
      fetchCarts();
    } else {
      const d = await res.json();
      alert(d.detail || 'Failed to send');
    }
    setActionLoading('');
  };

  const sendAllReminders = async () => {
    if (!window.confirm('Send reminders to all eligible abandoned carts?')) return;
    setActionLoading('all');
    const res = await fetch(`${API}/api/admin/abandoned-carts/send-all-reminders`, {
      method: 'POST', headers,
    });
    const d = await res.json();
    alert(d.message || `Sent ${d.sent} reminders`);
    fetchCarts();
    setActionLoading('');
  };

  const deleteCart = async (cartId) => {
    setActionLoading(cartId);
    await fetch(`${API}/api/admin/abandoned-carts/${cartId}`, { method: 'DELETE', headers });
    fetchCarts();
    setActionLoading('');
  };

  const timeSince = (dateStr) => {
    const diff = Date.now() - new Date(dateStr).getTime();
    const hours = Math.floor(diff / 3600000);
    if (hours < 1) return `${Math.floor(diff / 60000)}m ago`;
    if (hours < 24) return `${hours}h ago`;
    return `${Math.floor(hours / 24)}d ago`;
  };

  return (
    <div data-testid="admin-abandoned-carts-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Abandoned Carts</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            {data.count} abandoned · ${data.totalValue.toFixed(2)} potential revenue
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            onClick={sendAllReminders}
            disabled={actionLoading === 'all' || data.count === 0}
            className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none"
            data-testid="send-all-reminders-btn"
          >
            <Send className="w-4 h-4 mr-2" />
            {actionLoading === 'all' ? 'Sending...' : 'Send All Reminders'}
          </Button>
          <Button variant="ghost" size="sm" onClick={fetchCarts} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-[#0A0A0A] border border-white/10 p-4">
          <ShoppingCart className="w-5 h-5 text-[#FF9500] mb-2" />
          <p className="text-xl font-bold text-white">{data.count}</p>
          <p className="text-xs text-[#A1A1AA]">Abandoned Carts</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-4">
          <DollarSign className="w-5 h-5 text-[#FF3B30] mb-2" />
          <p className="text-xl font-bold text-white">${data.totalValue.toFixed(2)}</p>
          <p className="text-xs text-[#A1A1AA]">Recoverable Revenue</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-4">
          <Mail className="w-5 h-5 text-[#34C759] mb-2" />
          <p className="text-xl font-bold text-white">{data.carts.filter(c => c.reminderSent).length}</p>
          <p className="text-xs text-[#A1A1AA]">Reminders Sent</p>
        </div>
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : data.carts.length === 0 ? (
        <div className="bg-[#0A0A0A] border border-white/10 p-8 text-center">
          <ShoppingCart className="w-8 h-8 text-[#52525B] mx-auto mb-3" />
          <p className="text-[#A1A1AA]">No abandoned carts at the moment.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {data.carts.map(cart => (
            <div key={cart.id} className="bg-[#0A0A0A] border border-white/10 p-4" data-testid={`abandoned-cart-${cart.id}`}>
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-sm font-semibold text-white">{cart.email}</span>
                    <span className="text-xs text-[#52525B] flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {timeSince(cart.updatedAt)}
                    </span>
                    {cart.reminderSent && (
                      <span className="text-[10px] font-bold uppercase px-2 py-0.5 bg-[#FF9500]/20 text-[#FF9500]">
                        {cart.reminderCount}x reminded
                      </span>
                    )}
                  </div>

                  {/* Items */}
                  <div className="flex flex-wrap gap-2 mb-2">
                    {cart.items?.map((item, i) => (
                      <span key={i} className="text-xs bg-[#1C1C1E] text-[#A1A1AA] px-2 py-1">
                        {item.name} ({item.dosage})
                      </span>
                    ))}
                  </div>

                  <p className="text-sm font-bold text-[#FF3B30]">${cart.subtotal?.toFixed(2)}</p>
                </div>

                <div className="flex gap-2 ml-4">
                  <Button
                    size="sm"
                    onClick={() => sendReminder(cart.id)}
                    disabled={actionLoading === cart.id}
                    className="bg-[#FF9500] hover:bg-[#e08600] text-white rounded-none h-8 text-xs"
                    data-testid={`send-reminder-${cart.id}`}
                  >
                    <Mail className="w-3 h-3 mr-1" />
                    {actionLoading === cart.id ? '...' : 'Send Reminder'}
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => deleteCart(cart.id)}
                    disabled={actionLoading === cart.id}
                    className="text-[#52525B] hover:text-[#FF3B30] h-8"
                    data-testid={`delete-cart-${cart.id}`}
                  >
                    <Trash2 className="w-3 h-3" />
                  </Button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Info */}
      <div className="mt-6 bg-[#0A0A0A] border border-white/10 p-4">
        <p className="text-xs text-[#52525B]">
          <strong className="text-[#A1A1AA]">How it works:</strong> When a customer enters their email at checkout but doesn't complete the order,
          their cart is saved here. You can send up to 3 reminder emails per cart. "Send All Reminders" sends to carts abandoned for 1+ hour
          that haven't been reminded in the last 24 hours.
        </p>
      </div>
    </div>
  );
}
