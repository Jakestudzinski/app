import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { useSearchParams } from 'react-router-dom';
import { Package, Truck, Mail, RefreshCw, ChevronDown, ChevronUp, X, Send, StickyNote, Search } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Textarea } from '../../components/ui/textarea';
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from '../../components/ui/select';

const STATUS_COLORS = {
  pending: 'bg-[#FF9500]/20 text-[#FF9500]',
  processing: 'bg-[#007AFF]/20 text-[#007AFF]',
  shipped: 'bg-[#34C759]/20 text-[#34C759]',
  completed: 'bg-[#34C759]/20 text-[#34C759]',
  cancelled: 'bg-[#FF3B30]/20 text-[#FF3B30]',
};

const PAYMENT_COLORS = {
  unpaid: 'bg-[#FF3B30]/20 text-[#FF3B30]',
  paid: 'bg-[#34C759]/20 text-[#34C759]',
  refunded: 'bg-[#FF9500]/20 text-[#FF9500]',
};

export default function AdminOrdersPage() {
  const { token } = useAdminAuth();
  const [searchParams] = useSearchParams();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedOrder, setExpandedOrder] = useState(null);
  const [statusFilter, setStatusFilter] = useState(searchParams.get('status') || 'all');
  const [searchQuery, setSearchQuery] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [trackingInput, setTrackingInput] = useState({});
  const [noteInput, setNoteInput] = useState('');
  const [actionLoading, setActionLoading] = useState('');
  const API = process.env.REACT_APP_BACKEND_URL;

  const fetchOrders = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (searchQuery) params.set('search', searchQuery);
    if (statusFilter && statusFilter !== 'all') params.set('status', statusFilter);
    if (dateFrom) params.set('dateFrom', dateFrom);
    if (dateTo) params.set('dateTo', dateTo);
    fetch(`${API}/api/admin/orders?${params}`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.json())
      .then(d => setOrders(d.orders || []))
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchOrders(); }, [token, statusFilter, dateFrom, dateTo]);

  const filtered = statusFilter === 'all' ? orders : orders.filter(o => o.status === statusFilter);

  const updateStatus = async (orderId, status, paymentStatus) => {
    setActionLoading(orderId);
    const body = {};
    if (status) body.status = status;
    if (paymentStatus) body.paymentStatus = paymentStatus;
    await fetch(`${API}/api/admin/orders/${orderId}/status`, {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    fetchOrders();
    setActionLoading('');
  };

  const addTracking = async (orderId) => {
    const t = trackingInput[orderId];
    if (!t?.number) return;
    setActionLoading(orderId);
    await fetch(`${API}/api/admin/orders/${orderId}/tracking`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ trackingNumber: t.number, carrier: t.carrier || 'USPS' }),
    });
    setTrackingInput(p => ({ ...p, [orderId]: undefined }));
    fetchOrders();
    setActionLoading('');
  };

  const resendConfirmation = async (orderId) => {
    setActionLoading(orderId);
    await fetch(`${API}/api/admin/orders/${orderId}/resend-confirmation`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
    });
    setActionLoading('');
    alert('Confirmation email resent!');
  };

  const addNote = async (orderId) => {
    if (!noteInput.trim()) return;
    setActionLoading(orderId);
    await fetch(`${API}/api/admin/orders/${orderId}/notes`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ note: noteInput }),
    });
    setNoteInput('');
    fetchOrders();
    setActionLoading('');
  };

  return (
    <div data-testid="admin-orders-page">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold text-white">Orders</h1>
        <Button variant="ghost" size="sm" onClick={fetchOrders} className="text-[#A1A1AA]" data-testid="refresh-orders-btn">
          <RefreshCw className="w-4 h-4" />
        </Button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <div className="relative flex-1 max-w-xs">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[#52525B]" />
          <Input
            placeholder="Search orders, name, email..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && fetchOrders()}
            className="bg-[#1C1C1E] border-white/10 rounded-none h-9 pl-9 text-white text-sm"
            data-testid="order-search-input"
          />
        </div>
        <Select value={statusFilter} onValueChange={setStatusFilter}>
          <SelectTrigger className="w-36 bg-[#1C1C1E] border-white/10 rounded-none h-9" data-testid="order-status-filter">
            <SelectValue />
          </SelectTrigger>
          <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
            {['all', 'pending', 'processing', 'shipped', 'completed', 'cancelled'].map(s => (
              <SelectItem key={s} value={s} className="capitalize">{s === 'all' ? 'All Status' : s}</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Input
          type="date"
          value={dateFrom}
          onChange={e => setDateFrom(e.target.value)}
          className="bg-[#1C1C1E] border-white/10 rounded-none h-9 text-white text-sm w-36"
          data-testid="date-from-input"
        />
        <span className="text-[#52525B] text-sm">to</span>
        <Input
          type="date"
          value={dateTo}
          onChange={e => setDateTo(e.target.value)}
          className="bg-[#1C1C1E] border-white/10 rounded-none h-9 text-white text-sm w-36"
          data-testid="date-to-input"
        />
        {(searchQuery || dateFrom || dateTo || statusFilter !== 'all') && (
          <Button variant="ghost" size="sm" onClick={() => { setSearchQuery(''); setDateFrom(''); setDateTo(''); setStatusFilter('all'); }} className="text-[#FF3B30] text-xs">
            Clear
          </Button>
        )}
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading orders...</p>
      ) : filtered.length === 0 ? (
        <p className="text-[#A1A1AA]">No orders found.</p>
      ) : (
        <div className="space-y-3">
          {filtered.map(order => (
            <div key={order.orderId} className="bg-[#0A0A0A] border border-white/10" data-testid={`order-row-${order.orderId}`}>
              {/* Order header row */}
              <button
                onClick={() => setExpandedOrder(expandedOrder === order.orderId ? null : order.orderId)}
                className="w-full flex items-center justify-between p-4 text-left hover:bg-white/[0.02] transition-colors"
              >
                <div className="flex items-center gap-4 flex-wrap">
                  <span className="text-sm font-bold text-[#FF3B30] font-mono">{order.orderId}</span>
                  <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${STATUS_COLORS[order.status] || ''}`}>
                    {order.status}
                  </span>
                  <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${PAYMENT_COLORS[order.paymentStatus] || ''}`}>
                    {order.paymentStatus}
                  </span>
                  <span className="text-sm text-[#A1A1AA]">
                    {order.customer?.firstName} {order.customer?.lastName}
                  </span>
                  <span className="text-sm font-semibold text-white">${order.total?.toFixed(2)}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-[#52525B]">{order.createdAt?.slice(0, 10)}</span>
                  {expandedOrder === order.orderId ? <ChevronUp className="w-4 h-4 text-[#52525B]" /> : <ChevronDown className="w-4 h-4 text-[#52525B]" />}
                </div>
              </button>

              {/* Expanded detail */}
              {expandedOrder === order.orderId && (
                <div className="border-t border-white/10 p-4 space-y-4">
                  {/* Customer + Shipping */}
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <p className="text-xs text-[#A1A1AA] uppercase mb-2">Customer</p>
                      <p className="text-sm text-white">{order.customer?.firstName} {order.customer?.lastName}</p>
                      <p className="text-sm text-[#A1A1AA]">{order.customer?.email}</p>
                      <p className="text-sm text-[#A1A1AA]">{order.customer?.phone}</p>
                    </div>
                    <div>
                      <p className="text-xs text-[#A1A1AA] uppercase mb-2">Shipping Address</p>
                      <p className="text-sm text-white">{order.shippingAddress?.address}</p>
                      {order.shippingAddress?.apartment && <p className="text-sm text-white">{order.shippingAddress.apartment}</p>}
                      <p className="text-sm text-white">
                        {order.shippingAddress?.city}, {order.shippingAddress?.state} {order.shippingAddress?.zipCode}
                      </p>
                    </div>
                  </div>

                  {/* Items */}
                  <div>
                    <p className="text-xs text-[#A1A1AA] uppercase mb-2">Items</p>
                    <div className="bg-[#050505] border border-white/5 divide-y divide-white/5">
                      {order.items?.map((item, i) => (
                        <div key={i} className="flex items-center justify-between px-3 py-2 text-sm">
                          <span className="text-white">{item.name} ({item.dosage})</span>
                          <span className="text-[#A1A1AA]">
                            {item.isBulk ? `${item.bulkQty} units` : `x${item.quantity}`} — ${item.price?.toFixed(2)}
                          </span>
                        </div>
                      ))}
                    </div>
                    <div className="flex justify-end gap-6 mt-2 text-sm">
                      <span className="text-[#A1A1AA]">Subtotal: ${order.subtotal?.toFixed(2)}</span>
                      <span className="text-[#A1A1AA]">Shipping: ${order.shippingCost?.toFixed(2)}</span>
                      <span className="text-white font-bold">Total: ${order.total?.toFixed(2)}</span>
                    </div>
                  </div>

                  {/* Tracking info */}
                  {order.trackingNumber && (
                    <div className="bg-[#34C759]/10 border border-[#34C759]/20 p-3">
                      <p className="text-xs text-[#34C759] font-bold mb-1">TRACKING</p>
                      <p className="text-sm text-white">{order.carrier}: {order.trackingNumber}</p>
                    </div>
                  )}

                  {/* Notes */}
                  {order.notes?.length > 0 && (
                    <div>
                      <p className="text-xs text-[#A1A1AA] uppercase mb-2">Notes</p>
                      <div className="space-y-2">
                        {order.notes.map((n, i) => (
                          <div key={i} className="bg-[#050505] border border-white/5 p-2 text-sm">
                            <p className="text-white">{n.text}</p>
                            <p className="text-[10px] text-[#52525B] mt-1">{n.author} — {n.createdAt?.slice(0, 16)}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Actions */}
                  <div className="border-t border-white/10 pt-4 space-y-3">
                    <p className="text-xs text-[#A1A1AA] uppercase mb-2">Actions</p>

                    {/* Status update */}
                    <div className="flex flex-wrap gap-2">
                      {['pending', 'processing', 'shipped', 'completed', 'cancelled'].map(s => (
                        <Button
                          key={s}
                          size="sm"
                          variant={order.status === s ? 'default' : 'outline'}
                          disabled={actionLoading === order.orderId}
                          onClick={() => updateStatus(order.orderId, s)}
                          className={`rounded-none text-xs capitalize ${order.status === s ? 'bg-[#FF3B30] text-white' : 'border-white/10 text-[#A1A1AA]'}`}
                          data-testid={`set-status-${s}-${order.orderId}`}
                        >
                          {s}
                        </Button>
                      ))}
                    </div>

                    {/* Payment status */}
                    <div className="flex flex-wrap gap-2">
                      {['unpaid', 'paid', 'refunded'].map(ps => (
                        <Button
                          key={ps}
                          size="sm"
                          variant={order.paymentStatus === ps ? 'default' : 'outline'}
                          disabled={actionLoading === order.orderId}
                          onClick={() => updateStatus(order.orderId, null, ps)}
                          className={`rounded-none text-xs capitalize ${order.paymentStatus === ps ? 'bg-[#007AFF] text-white' : 'border-white/10 text-[#A1A1AA]'}`}
                          data-testid={`set-payment-${ps}-${order.orderId}`}
                        >
                          {ps}
                        </Button>
                      ))}
                    </div>

                    {/* Tracking input */}
                    {!order.trackingNumber && (
                      <div className="flex gap-2">
                        <Select
                          value={trackingInput[order.orderId]?.carrier || 'USPS'}
                          onValueChange={v => setTrackingInput(p => ({ ...p, [order.orderId]: { ...p[order.orderId], carrier: v } }))}
                        >
                          <SelectTrigger className="w-28 bg-[#1C1C1E] border-white/10 rounded-none h-9">
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                            {['USPS', 'UPS', 'FedEx'].map(c => <SelectItem key={c} value={c}>{c}</SelectItem>)}
                          </SelectContent>
                        </Select>
                        <Input
                          placeholder="Tracking number"
                          value={trackingInput[order.orderId]?.number || ''}
                          onChange={e => setTrackingInput(p => ({ ...p, [order.orderId]: { ...p[order.orderId], number: e.target.value } }))}
                          className="flex-1 bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white text-sm"
                          data-testid={`tracking-input-${order.orderId}`}
                        />
                        <Button
                          size="sm"
                          onClick={() => addTracking(order.orderId)}
                          disabled={actionLoading === order.orderId}
                          className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-9 px-4"
                          data-testid={`send-tracking-${order.orderId}`}
                        >
                          <Truck className="w-4 h-4 mr-1" /> Ship
                        </Button>
                      </div>
                    )}

                    {/* Resend + Note */}
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => resendConfirmation(order.orderId)}
                        disabled={actionLoading === order.orderId}
                        className="border-white/10 text-[#A1A1AA] rounded-none h-9"
                        data-testid={`resend-email-${order.orderId}`}
                      >
                        <Mail className="w-4 h-4 mr-1" /> Resend Confirmation
                      </Button>
                    </div>

                    {/* Add note */}
                    <div className="flex gap-2">
                      <Input
                        placeholder="Add a note..."
                        value={expandedOrder === order.orderId ? noteInput : ''}
                        onChange={e => setNoteInput(e.target.value)}
                        className="flex-1 bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white text-sm"
                        data-testid={`note-input-${order.orderId}`}
                      />
                      <Button
                        size="sm"
                        onClick={() => addNote(order.orderId)}
                        disabled={actionLoading === order.orderId || !noteInput.trim()}
                        className="bg-[#FF9500] hover:bg-[#e08600] text-white rounded-none h-9 px-4"
                        data-testid={`add-note-${order.orderId}`}
                      >
                        <StickyNote className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
