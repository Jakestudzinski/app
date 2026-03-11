import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { Package, Search, ChevronLeft, ChevronRight, Eye, Truck, Clock, Check, X, AlertTriangle, DollarSign, RefreshCcw, Send, FileText, ArrowUpDown, Trash2, Bitcoin, CheckCircle } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

export default function AdminOrdersPage() {
  const { token } = useAdminAuth();
  const [orders, setOrders] = useState([]);
  const [totalOrders, setTotalOrders] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [trackingForm, setTrackingForm] = useState({ carrier: 'USPS', trackingNumber: '' });
  const [shipmentItems, setShipmentItems] = useState({});
  const [noteText, setNoteText] = useState('');
  const [loading, setLoading] = useState(true);
  const [sortField, setSortField] = useState('createdAt');
  const [sortDir, setSortDir] = useState(-1);
  const [refundStats, setRefundStats] = useState({ totalRefunds: 0, totalAmount: 0 });

  // Refund modal state
  const [refundModal, setRefundModal] = useState(null); // { orderId, total, totalRefunded }
  const [refundStep, setRefundStep] = useState('type'); // 'type' | 'amount' | 'confirm'
  const [refundType, setRefundType] = useState('full');
  const [refundAmount, setRefundAmount] = useState('');
  const [refundReason, setRefundReason] = useState('');
  const [refundLoading, setRefundLoading] = useState(false);
  const [refundResult, setRefundResult] = useState(null);

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  const limit = 20;

  useEffect(() => { fetchOrders(); fetchRefundStats(); }, [page, statusFilter, sortField, sortDir]);

  const fetchOrders = async () => {
    setLoading(true);
    const params = new URLSearchParams({ page, limit, sort: sortField, dir: sortDir });
    if (statusFilter !== 'all') params.set('status', statusFilter);
    if (search) params.set('search', search);
    const res = await fetch(`${API}/api/admin/orders?${params}`, { headers });
    const data = await res.json();
    setOrders(data.orders || []);
    setTotalOrders(data.total || 0);
    setLoading(false);
  };

  const fetchRefundStats = async () => {
    const res = await fetch(`${API}/api/admin/refunds/stats`, { headers });
    const data = await res.json();
    setRefundStats(data);
  };

  const updateStatus = async (orderId, status) => {
    await fetch(`${API}/api/admin/orders/${orderId}/status`, {
      method: 'PATCH', headers, body: JSON.stringify({ status }),
    });
    fetchOrders();
    if (selectedOrder?.orderId === orderId) {
      setSelectedOrder(prev => ({ ...prev, status }));
    }
  };

  const addTracking = async (orderId) => {
    if (!trackingForm.carrier || !trackingForm.trackingNumber) return;
    const items = Object.entries(shipmentItems)
      .filter(([, v]) => v.checked)
      .map(([, v]) => ({ productId: v.productId, name: v.name, dosage: v.dosage, quantity: v.quantity }));
    await fetch(`${API}/api/admin/orders/${orderId}/tracking`, {
      method: 'POST', headers,
      body: JSON.stringify({ ...trackingForm, items }),
    });
    setTrackingForm({ carrier: 'USPS', trackingNumber: '' });
    setShipmentItems({});
    fetchOrders();
    // Refresh selected order
    const res = await fetch(`${API}/api/admin/orders/${orderId}`, { headers });
    const data = await res.json();
    setSelectedOrder(data);
  };

  const markAsPaid = async (orderId) => {
    if (!window.confirm(`Mark order ${orderId} as PAID?`)) return;
    await fetch(`${API}/api/admin/orders/${orderId}/status`, {
      method: 'PATCH', headers, body: JSON.stringify({ paymentStatus: 'paid' }),
    });
    fetchOrders();
    if (selectedOrder?.orderId === orderId) {
      setSelectedOrder(prev => ({ ...prev, paymentStatus: 'paid' }));
    }
  };

  const addNote = async (orderId) => {
    if (!noteText.trim()) return;
    await fetch(`${API}/api/admin/orders/${orderId}/notes`, {
      method: 'POST', headers, body: JSON.stringify({ note: noteText }),
    });
    setNoteText('');
    const res = await fetch(`${API}/api/admin/orders/${orderId}`, { headers });
    const data = await res.json();
    setSelectedOrder(data);
  };

  const resendConfirmation = async (orderId) => {
    await fetch(`${API}/api/admin/orders/${orderId}/resend-confirmation`, {
      method: 'POST', headers,
    });
  };

  const confirmBtcPayment = async (orderId) => {
    if (!window.confirm(`Mark BTC payment as RECEIVED for order ${orderId}? This will send a confirmation email to the customer.`)) return;
    await fetch(`${API}/api/admin/orders/${orderId}/status`, {
      method: 'PATCH', headers, body: JSON.stringify({ paymentStatus: 'paid' }),
    });
    fetchOrders();
    if (selectedOrder?.orderId === orderId) {
      setSelectedOrder(prev => ({ ...prev, paymentStatus: 'paid' }));
    }
  };

  const deleteOrder = async (orderId) => {
    if (!window.confirm(`Delete order ${orderId.slice(0, 12)}? This cannot be undone.`)) return;
    await fetch(`${API}/api/admin/orders/${orderId}`, {
      method: 'DELETE', headers,
    });
    fetchOrders();
    fetchRefundStats();
    if (selectedOrder?.orderId === orderId) setSelectedOrder(null);
  };

  // Refund handlers
  const openRefundModal = (order) => {
    const totalRefunded = order.totalRefunded || 0;
    const remaining = order.total - totalRefunded;
    setRefundModal({ orderId: order.orderId, total: order.total, totalRefunded, remaining });
    setRefundStep('type');
    setRefundType('full');
    setRefundAmount(remaining.toFixed(2));
    setRefundReason('');
    setRefundResult(null);
  };

  const handleRefundTypeSelect = (type) => {
    setRefundType(type);
    if (type === 'full') {
      setRefundAmount(refundModal.remaining.toFixed(2));
    } else {
      setRefundAmount('');
    }
    setRefundStep('amount');
  };

  const handleRefundConfirm = async () => {
    setRefundLoading(true);
    const res = await fetch(`${API}/api/admin/orders/${refundModal.orderId}/refund`, {
      method: 'POST', headers,
      body: JSON.stringify({ amount: parseFloat(refundAmount), type: refundType, reason: refundReason }),
    });
    const data = await res.json();
    setRefundLoading(false);

    if (data.success) {
      setRefundResult({ success: true, refund: data.refund, totalRefunded: data.totalRefunded });
      fetchOrders();
      fetchRefundStats();
    } else {
      setRefundResult({ success: false, error: data.detail || 'Refund failed' });
    }
  };

  const statusColors = {
    pending: 'bg-[#FF9500]/20 text-[#FF9500]',
    processing: 'bg-[#007AFF]/20 text-[#007AFF]',
    partially_shipped: 'bg-[#AF52DE]/20 text-[#AF52DE]',
    shipped: 'bg-[#5856D6]/20 text-[#5856D6]',
    completed: 'bg-[#34C759]/20 text-[#34C759]',
    cancelled: 'bg-[#FF3B30]/20 text-[#FF3B30]',
    refunded: 'bg-[#FF3B30]/20 text-[#FF3B30]',
  };

  const paymentColors = {
    paid: 'text-[#34C759]',
    pending: 'text-[#FF9500]',
    failed: 'text-[#FF3B30]',
    refunded: 'text-[#FF3B30]',
    partial_refund: 'text-[#FF9500]',
  };

  const totalPages = Math.ceil(totalOrders / limit);

  return (
    <div className="space-y-4" data-testid="admin-orders-page">
      {/* Header with Refund Stats */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">Orders</h1>
          <p className="text-sm text-[#A1A1AA]">{totalOrders} total orders</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 px-4 py-2 flex items-center gap-4" data-testid="refund-stats">
          <div className="flex items-center gap-2">
            <RefreshCcw className="w-4 h-4 text-[#FF3B30]" />
            <span className="text-xs text-[#A1A1AA]">Refunds:</span>
            <span className="text-sm font-bold text-[#FF3B30]" data-testid="refund-count">{refundStats.totalRefunds}</span>
          </div>
          <div className="w-px h-6 bg-white/10" />
          <div className="flex items-center gap-1">
            <DollarSign className="w-3 h-3 text-[#FF3B30]" />
            <span className="text-sm font-bold text-[#FF3B30]" data-testid="refund-total">{refundStats.totalAmount.toFixed(2)}</span>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
          <Input
            value={search}
            onChange={e => setSearch(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && fetchOrders()}
            placeholder="Search by order ID, email, name..."
            className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-9 pl-10"
            data-testid="order-search"
          />
        </div>
        {['all', 'pending', 'processing', 'shipped', 'completed', 'cancelled'].map(s => (
          <button key={s} onClick={() => { setStatusFilter(s); setPage(1); }}
            className={`text-xs px-3 py-1.5 font-bold uppercase ${statusFilter === s ? 'bg-[#FF3B30] text-white' : 'bg-[#1C1C1E] text-[#A1A1AA] hover:text-white'}`}
            data-testid={`filter-${s}`}
          >{s}</button>
        ))}
      </div>

      {/* Orders Table */}
      <div className="bg-[#0A0A0A] border border-white/10">
        <table className="w-full">
          <thead>
            <tr className="text-[10px] text-[#52525B] uppercase tracking-wider border-b border-white/5">
              <th className="text-left p-3 cursor-pointer" onClick={() => { setSortField('orderId'); setSortDir(d => d * -1); }}>
                <span className="flex items-center gap-1">Order <ArrowUpDown className="w-3 h-3" /></span>
              </th>
              <th className="text-left p-3">Customer</th>
              <th className="text-left p-3">Items</th>
              <th className="text-right p-3 cursor-pointer" onClick={() => { setSortField('total'); setSortDir(d => d * -1); }}>
                <span className="flex items-center gap-1 justify-end">Total <ArrowUpDown className="w-3 h-3" /></span>
              </th>
              <th className="text-center p-3">Status</th>
              <th className="text-center p-3">Payment</th>
              <th className="text-center p-3 cursor-pointer" onClick={() => { setSortField('createdAt'); setSortDir(d => d * -1); }}>
                <span className="flex items-center gap-1 justify-center">Date <ArrowUpDown className="w-3 h-3" /></span>
              </th>
              <th className="text-center p-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={8} className="text-center py-8 text-[#52525B]">Loading...</td></tr>
            ) : orders.length === 0 ? (
              <tr><td colSpan={8} className="text-center py-8 text-[#52525B]">No orders found</td></tr>
            ) : orders.map(order => (
              <tr key={order.orderId} className="border-b border-white/5 hover:bg-white/[0.02]">
                <td className="p-3">
                  <button onClick={() => setSelectedOrder(order)} className="text-xs text-[#FF3B30] hover:underline font-mono" data-testid={`view-order-${order.orderId}`}>
                    {order.orderId?.slice(0, 12)}
                  </button>
                </td>
                <td className="p-3">
                  <p className="text-xs text-white">{order.customer?.firstName} {order.customer?.lastName}</p>
                  <p className="text-[10px] text-[#52525B]">{order.customer?.email}</p>
                </td>
                <td className="p-3 text-xs text-[#A1A1AA]">{order.items?.length || 0} item{order.items?.length !== 1 ? 's' : ''}</td>
                <td className="p-3 text-right">
                  <span className="text-sm font-bold text-white">${order.total?.toFixed(2)}</span>
                  {order.totalRefunded > 0 && (
                    <p className="text-[10px] text-[#FF3B30]">-${order.totalRefunded.toFixed(2)} refunded</p>
                  )}
                </td>
                <td className="p-3 text-center">
                  <span className={`text-[10px] font-bold uppercase px-2 py-0.5 ${statusColors[order.status] || 'text-[#A1A1AA]'}`}>
                    {order.status}
                  </span>
                </td>
                <td className="p-3 text-center">
                  <span className={`text-[10px] font-bold uppercase ${paymentColors[order.paymentStatus] || 'text-[#A1A1AA]'}`}>
                    {order.paymentStatus?.replace('_', ' ')}
                  </span>
                </td>
                <td className="p-3 text-center text-xs text-[#52525B]">{order.createdAt?.slice(0, 10)}</td>
                <td className="p-3 text-center">
                  <div className="flex items-center justify-center gap-1">
                    <button onClick={() => setSelectedOrder(order)} className="p-1 hover:text-white text-[#52525B]" data-testid={`view-btn-${order.orderId}`}>
                      <Eye className="w-3.5 h-3.5" />
                    </button>
                    {order.paymentStatus === 'unpaid' && (
                      <button onClick={() => markAsPaid(order.orderId)} className="p-1 hover:text-[#34C759] text-[#52525B]" title="Mark as Paid" data-testid={`mark-paid-btn-${order.orderId}`}>
                        <CheckCircle className="w-3.5 h-3.5" />
                      </button>
                    )}
                    <button onClick={() => openRefundModal(order)} className="p-1 hover:text-[#FF3B30] text-[#52525B]" title="Issue Refund" data-testid={`refund-btn-${order.orderId}`}>
                      <RefreshCcw className="w-3.5 h-3.5" />
                    </button>
                    {(order.paymentStatus === 'unpaid' || order.status === 'pending') && (
                      <button onClick={() => deleteOrder(order.orderId)} className="p-1 hover:text-[#FF3B30] text-[#52525B]" title="Delete Order" data-testid={`delete-btn-${order.orderId}`}>
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-3">
          <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
            className="p-1.5 bg-[#1C1C1E] text-[#A1A1AA] hover:text-white disabled:opacity-30">
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-xs text-[#A1A1AA]">{page} / {totalPages}</span>
          <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}
            className="p-1.5 bg-[#1C1C1E] text-[#A1A1AA] hover:text-white disabled:opacity-30">
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Order Detail Drawer */}
      {selectedOrder && (
        <div className="fixed inset-0 bg-black/60 z-50 flex justify-end" onClick={() => setSelectedOrder(null)}>
          <div className="w-full max-w-lg bg-[#0A0A0A] border-l border-white/10 overflow-y-auto" onClick={e => e.stopPropagation()} data-testid="order-detail-drawer">
            <div className="p-4 border-b border-white/10 flex items-center justify-between sticky top-0 bg-[#0A0A0A] z-10">
              <h2 className="text-sm font-bold text-white font-mono">{selectedOrder.orderId}</h2>
              <button onClick={() => setSelectedOrder(null)} className="text-[#A1A1AA] hover:text-white"><X className="w-5 h-5" /></button>
            </div>

            <div className="p-4 space-y-4">
              {/* Customer */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Customer</h3>
                <p className="text-sm text-white">{selectedOrder.customer?.firstName} {selectedOrder.customer?.lastName}</p>
                <p className="text-xs text-[#A1A1AA]">{selectedOrder.customer?.email}</p>
                <p className="text-xs text-[#52525B]">{selectedOrder.customer?.phone}</p>
                {selectedOrder.clientIp && (
                  <p className="text-xs text-[#FF9500] font-mono mt-1">IP: {selectedOrder.clientIp}</p>
                )}
              </div>

              {/* Shipping Address */}
              {selectedOrder.shippingAddress && (
                <div>
                  <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Shipping Address</h3>
                  <p className="text-sm text-white">{selectedOrder.shippingAddress.address}{selectedOrder.shippingAddress.apartment ? `, ${selectedOrder.shippingAddress.apartment}` : ''}</p>
                  <p className="text-sm text-white">{selectedOrder.shippingAddress.city}, {selectedOrder.shippingAddress.state} {selectedOrder.shippingAddress.zipCode}</p>
                </div>
              )}

              {/* Items */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Items</h3>
                {selectedOrder.items?.map((item, i) => (
                  <div key={i} className="flex justify-between py-1 border-b border-white/5">
                    <span className="text-xs text-[#A1A1AA]">{item.name} {item.dosage} x{item.quantity}</span>
                    <span className="text-xs text-white">${(item.price * item.quantity).toFixed(2)}</span>
                  </div>
                ))}
                <div className="flex justify-between py-2 font-bold">
                  <span className="text-sm text-white">Total</span>
                  <span className="text-sm text-white">${selectedOrder.total?.toFixed(2)}</span>
                </div>
                {selectedOrder.totalRefunded > 0 && (
                  <div className="flex justify-between py-1">
                    <span className="text-xs text-[#FF3B30]">Refunded</span>
                    <span className="text-xs text-[#FF3B30]">-${selectedOrder.totalRefunded?.toFixed(2)}</span>
                  </div>
                )}
              </div>

              {/* Refund History */}
              {selectedOrder.refunds?.length > 0 && (
                <div>
                  <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Refund History</h3>
                  {selectedOrder.refunds.map(r => (
                    <div key={r.id} className="bg-[#1C1C1E] border border-white/5 p-2 mb-1">
                      <div className="flex justify-between">
                        <span className="text-xs text-[#FF3B30] font-bold">-${r.amount.toFixed(2)} ({r.type})</span>
                        <span className={`text-[9px] font-bold uppercase ${r.status === 'completed' ? 'text-[#34C759]' : r.status === 'failed_wc' ? 'text-[#FF3B30]' : 'text-[#FF9500]'}`}>{r.status}</span>
                      </div>
                      {r.reason && <p className="text-[10px] text-[#A1A1AA] mt-1">{r.reason}</p>}
                      <p className="text-[10px] text-[#52525B]">{r.createdAt?.slice(0, 10)} by {r.issuedBy}</p>
                    </div>
                  ))}
                </div>
              )}

              {/* Status */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Status</h3>
                <div className="flex gap-1 flex-wrap">
                  {['pending', 'processing', 'partially_shipped', 'shipped', 'completed', 'cancelled'].map(s => (
                    <button key={s} onClick={() => updateStatus(selectedOrder.orderId, s)}
                      className={`text-[10px] font-bold uppercase px-2 py-1 ${selectedOrder.status === s ? statusColors[s] : 'bg-[#1C1C1E] text-[#52525B] hover:text-white'}`}
                    >{s}</button>
                  ))}
                </div>
              </div>

              {/* Payment Actions */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Payment</h3>
                <div className="flex gap-2 items-center flex-wrap">
                  <span className={`text-xs font-bold uppercase ${paymentColors[selectedOrder.paymentStatus] || ''}`}>
                    {selectedOrder.paymentStatus?.replace('_', ' ')}
                  </span>
                  {selectedOrder.paymentMethod === 'btc' && (
                    <span className="text-[10px] text-[#FF9500] bg-[#FF9500]/10 px-2 py-0.5">BTC</span>
                  )}
                  <button onClick={() => openRefundModal(selectedOrder)}
                    className="text-[10px] font-bold uppercase px-2 py-1 bg-[#FF3B30]/20 text-[#FF3B30] hover:bg-[#FF3B30]/30"
                    data-testid="issue-refund-drawer-btn"
                  >
                    Issue Refund
                  </button>
                </div>

                {/* BTC Payment Details */}
                {selectedOrder.btcPayment && (
                  <div className="mt-3 bg-[#1C1C1E] border border-[#FF9500]/20 p-3 space-y-2">
                    <p className="text-[10px] text-[#FF9500] font-bold uppercase">Bitcoin Payment Details</p>
                    <div className="flex justify-between text-xs">
                      <span className="text-[#A1A1AA]">Amount:</span>
                      <span className="text-white font-mono">{selectedOrder.btcPayment.btcAmount} BTC</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-[#A1A1AA]">USD Value:</span>
                      <span className="text-white">${selectedOrder.total?.toFixed(2)}</span>
                    </div>
                    <div className="text-xs">
                      <span className="text-[#A1A1AA]">To: </span>
                      <span className="text-white font-mono text-[10px] break-all">{selectedOrder.btcPayment.address}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-[#A1A1AA]">Rate:</span>
                      <span className="text-[#52525B]">${selectedOrder.btcPayment.btcPrice?.toLocaleString()}/BTC</span>
                    </div>
                  </div>
                )}

                {/* Confirm Payment Button (any unpaid order) */}
                {selectedOrder.paymentStatus === 'unpaid' && (
                  <button
                    onClick={() => markAsPaid(selectedOrder.orderId)}
                    className="mt-3 w-full flex items-center justify-center gap-2 py-2.5 bg-[#34C759] hover:bg-[#2DB14E] text-white text-sm font-bold transition-colors"
                    data-testid="confirm-payment-drawer-btn"
                  >
                    <CheckCircle className="w-4 h-4" />
                    CONFIRM PAYMENT RECEIVED
                  </button>
                )}
                {selectedOrder.paymentStatus === 'paid' && (
                  <div className="mt-3 flex items-center gap-2 py-2 px-3 bg-[#34C759]/10 border border-[#34C759]/30">
                    <CheckCircle className="w-4 h-4 text-[#34C759]" />
                    <span className="text-xs text-[#34C759] font-bold">Payment Confirmed</span>
                  </div>
                )}
              </div>

              {/* Shipments & Tracking */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Shipments</h3>
                
                {/* Existing shipments */}
                {selectedOrder.shipments?.length > 0 && (
                  <div className="space-y-2 mb-3">
                    {selectedOrder.shipments.map((s, i) => (
                      <div key={i} className="bg-[#1C1C1E] border border-[#5856D6]/20 p-3">
                        <div className="flex items-center justify-between mb-1">
                          <span className="text-xs text-[#5856D6] font-bold">Shipment #{i + 1}</span>
                          <span className="text-[10px] text-[#52525B]">{s.shippedAt?.slice(0, 10)}</span>
                        </div>
                        <p className="text-xs text-white">{s.carrier}: <span className="font-mono">{s.trackingNumber}</span></p>
                        {s.items?.length > 0 && (
                          <div className="mt-1 pt-1 border-t border-white/5">
                            {s.items.map((item, j) => (
                              <p key={j} className="text-[10px] text-[#A1A1AA]">{item.name} {item.dosage} x{item.quantity}</p>
                            ))}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {/* Legacy single tracking (backwards compat) */}
                {!selectedOrder.shipments?.length && selectedOrder.trackingNumber && (
                  <div className="bg-[#1C1C1E] p-2 mb-3">
                    <p className="text-xs text-white">{selectedOrder.carrier || 'USPS'}: <span className="font-mono">{selectedOrder.trackingNumber}</span></p>
                  </div>
                )}

                {/* Add new shipment */}
                <div className="bg-[#0A0A0A] border border-white/5 p-3">
                  <p className="text-[10px] text-[#A1A1AA] font-bold uppercase mb-2">
                    {selectedOrder.shipments?.length > 0 ? 'Add Another Shipment' : 'Add Shipment'}
                  </p>
                  
                  {/* Item selection for partial shipment */}
                  {selectedOrder.items?.length > 1 && (
                    <div className="mb-2 space-y-1">
                      <p className="text-[10px] text-[#52525B]">Select items in this shipment:</p>
                      {selectedOrder.items.map((item, i) => {
                        const key = `${item.productId}-${i}`;
                        return (
                          <label key={key} className="flex items-center gap-2 text-xs text-[#A1A1AA] cursor-pointer hover:text-white">
                            <input
                              type="checkbox"
                              checked={shipmentItems[key]?.checked || false}
                              onChange={e => setShipmentItems(prev => ({
                                ...prev,
                                [key]: { checked: e.target.checked, productId: item.productId, name: item.name, dosage: item.dosage, quantity: item.quantity }
                              }))}
                              className="accent-[#5856D6]"
                            />
                            {item.name} {item.dosage} x{item.quantity}
                          </label>
                        );
                      })}
                    </div>
                  )}

                  <div className="flex gap-1">
                    <select
                      value={trackingForm.carrier}
                      onChange={e => setTrackingForm(f => ({ ...f, carrier: e.target.value }))}
                      className="bg-[#1C1C1E] border border-white/10 text-white text-xs h-7 w-24 px-1"
                    >
                      <option value="USPS">USPS</option>
                      <option value="UPS">UPS</option>
                      <option value="FedEx">FedEx</option>
                    </select>
                    <Input value={trackingForm.trackingNumber} onChange={e => setTrackingForm(f => ({ ...f, trackingNumber: e.target.value }))}
                      placeholder="Tracking #" className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-xs h-7 flex-1" />
                    <Button size="sm" onClick={() => addTracking(selectedOrder.orderId)} className="bg-[#5856D6] hover:bg-[#4B49B0] text-white rounded-none h-7 text-xs px-3">
                      <Truck className="w-3 h-3 mr-1" /> Ship
                    </Button>
                  </div>
                </div>
              </div>

              {/* Notes */}
              <div>
                <h3 className="text-[10px] text-[#52525B] uppercase tracking-wider mb-2">Notes</h3>
                {selectedOrder.notes?.map((n, i) => (
                  <div key={i} className="bg-[#1C1C1E] p-2 mb-1">
                    <p className="text-xs text-[#D4D4D8]">{n.text}</p>
                    <p className="text-[10px] text-[#52525B]">{n.createdAt?.slice(0, 10)} — {n.author}</p>
                  </div>
                ))}
                <div className="flex gap-1 mt-1">
                  <Input value={noteText} onChange={e => setNoteText(e.target.value)} placeholder="Add note..."
                    className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-xs h-7 flex-1" />
                  <Button size="sm" onClick={() => addNote(selectedOrder.orderId)} className="bg-[#34C759] text-white rounded-none h-7 text-xs px-2">
                    <FileText className="w-3 h-3" />
                  </Button>
                </div>
              </div>

              {/* Resend Confirmation */}
              <button onClick={() => resendConfirmation(selectedOrder.orderId)}
                className="w-full text-xs text-[#A1A1AA] hover:text-white bg-[#1C1C1E] py-2 flex items-center justify-center gap-2">
                <Send className="w-3 h-3" /> Resend Confirmation Email
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Refund Modal */}
      {refundModal && (
        <div className="fixed inset-0 bg-black/70 z-[60] flex items-center justify-center" onClick={() => setRefundModal(null)}>
          <div className="bg-[#0A0A0A] border border-white/10 w-full max-w-md p-6" onClick={e => e.stopPropagation()} data-testid="refund-modal">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-bold text-white flex items-center gap-2">
                <RefreshCcw className="w-5 h-5 text-[#FF3B30]" />
                Issue Refund
              </h2>
              <button onClick={() => setRefundModal(null)} className="text-[#A1A1AA] hover:text-white"><X className="w-5 h-5" /></button>
            </div>

            <div className="bg-[#1C1C1E] p-3 mb-4">
              <div className="flex justify-between text-xs">
                <span className="text-[#A1A1AA]">Order:</span>
                <span className="text-white font-mono">{refundModal.orderId?.slice(0, 12)}</span>
              </div>
              <div className="flex justify-between text-xs mt-1">
                <span className="text-[#A1A1AA]">Order Total:</span>
                <span className="text-white">${refundModal.total.toFixed(2)}</span>
              </div>
              {refundModal.totalRefunded > 0 && (
                <div className="flex justify-between text-xs mt-1">
                  <span className="text-[#A1A1AA]">Already Refunded:</span>
                  <span className="text-[#FF3B30]">${refundModal.totalRefunded.toFixed(2)}</span>
                </div>
              )}
              <div className="flex justify-between text-xs mt-1 pt-1 border-t border-white/10">
                <span className="text-[#A1A1AA]">Refundable:</span>
                <span className="text-[#34C759] font-bold">${refundModal.remaining.toFixed(2)}</span>
              </div>
            </div>

            {refundResult ? (
              /* Result */
              <div className="text-center py-4">
                {refundResult.success ? (
                  <>
                    <Check className="w-10 h-10 text-[#34C759] mx-auto mb-2" />
                    <p className="text-sm text-white font-bold mb-1">Refund Issued</p>
                    <p className="text-xs text-[#A1A1AA]">${refundResult.refund.amount.toFixed(2)} refunded</p>
                    <p className="text-[10px] text-[#52525B] mt-1">
                      Status: <span className={refundResult.refund.status === 'completed' ? 'text-[#34C759]' : 'text-[#FF9500]'}>{refundResult.refund.status}</span>
                    </p>
                    {refundResult.refund.wcError && (
                      <p className="text-[10px] text-[#FF9500] mt-1">WC Note: {refundResult.refund.wcError}</p>
                    )}
                    <Button onClick={() => setRefundModal(null)} className="mt-4 bg-[#1C1C1E] text-white rounded-none text-xs">Close</Button>
                  </>
                ) : (
                  <>
                    <AlertTriangle className="w-10 h-10 text-[#FF3B30] mx-auto mb-2" />
                    <p className="text-sm text-white font-bold mb-1">Refund Failed</p>
                    <p className="text-xs text-[#FF3B30]">{refundResult.error}</p>
                    <Button onClick={() => setRefundResult(null)} className="mt-4 bg-[#1C1C1E] text-white rounded-none text-xs">Try Again</Button>
                  </>
                )}
              </div>
            ) : refundStep === 'type' ? (
              /* Step 1: Choose type */
              <div>
                <p className="text-sm text-[#A1A1AA] mb-4">Is this a partial or full refund?</p>
                <div className="flex gap-3">
                  <button onClick={() => handleRefundTypeSelect('full')}
                    className="flex-1 py-4 bg-[#FF3B30]/10 border border-[#FF3B30]/30 hover:bg-[#FF3B30]/20 transition-colors text-center"
                    data-testid="refund-type-full">
                    <DollarSign className="w-6 h-6 text-[#FF3B30] mx-auto mb-1" />
                    <p className="text-sm font-bold text-white">Full Refund</p>
                    <p className="text-xs text-[#A1A1AA]">${refundModal.remaining.toFixed(2)}</p>
                  </button>
                  <button onClick={() => handleRefundTypeSelect('partial')}
                    className="flex-1 py-4 bg-[#FF9500]/10 border border-[#FF9500]/30 hover:bg-[#FF9500]/20 transition-colors text-center"
                    data-testid="refund-type-partial">
                    <DollarSign className="w-6 h-6 text-[#FF9500] mx-auto mb-1" />
                    <p className="text-sm font-bold text-white">Partial Refund</p>
                    <p className="text-xs text-[#A1A1AA]">Custom amount</p>
                  </button>
                </div>
              </div>
            ) : refundStep === 'amount' ? (
              /* Step 2: Enter amount */
              <div>
                <p className="text-sm text-[#A1A1AA] mb-3">
                  {refundType === 'full' ? 'Full refund amount:' : 'Enter refund amount:'}
                </p>
                <div className="relative mb-3">
                  <DollarSign className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
                  <Input
                    type="number"
                    step="0.01"
                    min="0.01"
                    max={refundModal.remaining}
                    value={refundAmount}
                    onChange={e => setRefundAmount(e.target.value)}
                    disabled={refundType === 'full'}
                    className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-lg h-12 pl-9 font-bold"
                    data-testid="refund-amount-input"
                  />
                </div>
                <Input
                  value={refundReason}
                  onChange={e => setRefundReason(e.target.value)}
                  placeholder="Reason for refund (optional)"
                  className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-xs h-9 mb-4"
                  data-testid="refund-reason-input"
                />
                <div className="flex gap-2">
                  <Button onClick={() => setRefundStep('type')} className="flex-1 bg-[#1C1C1E] text-white rounded-none text-xs">Back</Button>
                  <Button onClick={() => setRefundStep('confirm')}
                    disabled={!refundAmount || parseFloat(refundAmount) <= 0 || parseFloat(refundAmount) > refundModal.remaining}
                    className="flex-1 bg-[#FF3B30] text-white rounded-none text-xs"
                    data-testid="refund-next-btn"
                  >
                    Continue
                  </Button>
                </div>
              </div>
            ) : (
              /* Step 3: Confirm */
              <div>
                <div className="bg-[#FF3B30]/10 border border-[#FF3B30]/30 p-4 mb-4">
                  <p className="text-sm text-white font-bold mb-2 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-[#FF3B30]" />
                    Are you sure you want to issue this refund?
                  </p>
                  <div className="text-xs space-y-1">
                    <div className="flex justify-between">
                      <span className="text-[#A1A1AA]">Type:</span>
                      <span className="text-white font-bold uppercase">{refundType}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#A1A1AA]">Amount:</span>
                      <span className="text-[#FF3B30] font-bold text-base">${parseFloat(refundAmount).toFixed(2)}</span>
                    </div>
                    {refundReason && (
                      <div className="flex justify-between">
                        <span className="text-[#A1A1AA]">Reason:</span>
                        <span className="text-white">{refundReason}</span>
                      </div>
                    )}
                  </div>
                  <p className="text-[10px] text-[#FF9500] mt-2">This will process a refund through WooCommerce and return funds to the customer.</p>
                </div>
                <div className="flex gap-2">
                  <Button onClick={() => setRefundStep('amount')} className="flex-1 bg-[#1C1C1E] text-white rounded-none text-xs">Back</Button>
                  <Button onClick={handleRefundConfirm} disabled={refundLoading}
                    className="flex-1 bg-[#FF3B30] text-white rounded-none text-xs"
                    data-testid="refund-confirm-btn"
                  >
                    {refundLoading ? 'Processing...' : 'Confirm Refund'}
                  </Button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
