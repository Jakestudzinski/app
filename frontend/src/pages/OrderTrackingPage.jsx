import { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, Package, Truck, Clock, CheckCircle, XCircle } from 'lucide-react';
import { SEOHead } from '../components/SEOHead';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const STATUS_INFO = {
  pending: { icon: Clock, color: '#FF9500', label: 'Pending', desc: 'Your order has been received and is awaiting processing.' },
  processing: { icon: Package, color: '#007AFF', label: 'Processing', desc: 'Your order is being prepared for shipment.' },
  shipped: { icon: Truck, color: '#34C759', label: 'Shipped', desc: 'Your order is on the way!' },
  completed: { icon: CheckCircle, color: '#34C759', label: 'Completed', desc: 'Your order has been delivered.' },
  cancelled: { icon: XCircle, color: '#FF3B30', label: 'Cancelled', desc: 'This order has been cancelled.' },
};

const TRACKING_URLS = {
  USPS: (n) => `https://tools.usps.com/go/TrackConfirmAction?tLabels=${n}`,
  UPS: (n) => `https://www.ups.com/track?tracknum=${n}`,
  FedEx: (n) => `https://www.fedex.com/fedextrack/?trknbr=${n}`,
};

export const OrderTrackingPage = () => {
  const [orderId, setOrderId] = useState('');
  const [email, setEmail] = useState('');
  const [order, setOrder] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLookup = async (e) => {
    e.preventDefault();
    if (!orderId || !email) return;
    setError('');
    setOrder(null);
    setLoading(true);

    try {
      const res = await fetch(`${BACKEND_URL}/api/orders/lookup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ orderId: orderId.trim(), email: email.trim() }),
      });
      if (!res.ok) {
        const data = await res.json();
        setError(data.detail || 'Order not found');
      } else {
        setOrder(await res.json());
      }
    } catch {
      setError('Failed to look up order. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const statusInfo = order ? STATUS_INFO[order.status] || STATUS_INFO.pending : null;
  const StatusIcon = statusInfo?.icon || Package;

  return (
    <div className="min-h-screen py-12" data-testid="order-tracking-page">
      <SEOHead path="/track-order" />
      <div className="max-w-2xl mx-auto px-4">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-3xl font-bold text-white mb-2">Track Your Order</h1>
          <p className="text-[#A1A1AA] mb-8">Enter your order ID and email address to check the status of your order.</p>

          <form onSubmit={handleLookup} className="space-y-4 mb-8">
            <Input
              placeholder="Order ID (e.g., RPL-XXXXXXXX)"
              value={orderId}
              onChange={e => setOrderId(e.target.value)}
              className="bg-[#0A0A0A] border-white/10 h-12 rounded-none text-white uppercase"
              data-testid="tracking-order-id-input"
            />
            <Input
              placeholder="Email address used for the order"
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              className="bg-[#0A0A0A] border-white/10 h-12 rounded-none text-white"
              data-testid="tracking-email-input"
            />
            <Button
              type="submit"
              disabled={loading || !orderId || !email}
              className="w-full h-12 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none font-semibold"
              data-testid="tracking-lookup-btn"
            >
              <Search className="w-4 h-4 mr-2" />
              {loading ? 'Looking up...' : 'Track Order'}
            </Button>
          </form>

          {error && (
            <div className="bg-[#FF3B30]/10 border border-[#FF3B30]/20 p-4 text-[#FF3B30] text-sm" data-testid="tracking-error">
              {error}
            </div>
          )}

          {order && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4" data-testid="tracking-result">
              {/* Status card */}
              <div className="bg-[#0A0A0A] border border-white/10 p-6">
                <div className="flex items-center gap-4 mb-4">
                  <div className="w-12 h-12 flex items-center justify-center" style={{ backgroundColor: `${statusInfo.color}20` }}>
                    <StatusIcon className="w-6 h-6" style={{ color: statusInfo.color }} />
                  </div>
                  <div>
                    <p className="text-lg font-bold text-white">{statusInfo.label}</p>
                    <p className="text-sm text-[#A1A1AA]">{statusInfo.desc}</p>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-[#52525B]">Order ID</p>
                    <p className="text-white font-mono font-bold">{order.orderId}</p>
                  </div>
                  <div>
                    <p className="text-[#52525B]">Placed</p>
                    <p className="text-white">{order.createdAt?.slice(0, 10)}</p>
                  </div>
                  <div>
                    <p className="text-[#52525B]">Payment</p>
                    <p className={`font-semibold ${order.paymentStatus === 'paid' ? 'text-[#34C759]' : 'text-[#FF9500]'}`}>
                      {order.paymentStatus === 'paid' ? 'Confirmed' : order.paymentStatus === 'unpaid' ? 'Awaiting Confirmation' : order.paymentStatus?.charAt(0).toUpperCase() + order.paymentStatus?.slice(1)}
                    </p>
                  </div>
                  <div>
                    <p className="text-[#52525B]">Total</p>
                    <p className="text-white font-bold">${order.total?.toFixed(2)}</p>
                  </div>
                </div>

                {/* BTC payment status message */}
                {order.paymentStatus === 'unpaid' && (
                  <div className="mt-4 bg-[#FF9500]/10 border border-[#FF9500]/20 p-3">
                    <p className="text-xs text-[#FF9500] font-bold mb-1">AWAITING BTC PAYMENT CONFIRMATION</p>
                    <p className="text-[11px] text-[#A1A1AA]">
                      If you've already sent your Bitcoin payment, please allow up to 24 hours for manual verification.
                      To speed things up, email a screenshot of your transaction to{' '}
                      <a href={`mailto:support@redpep.shop?subject=BTC Payment - Order ${order.orderId}`} className="text-[#FF3B30] hover:underline">
                        support@redpep.shop
                      </a>{' '}
                      with your order number.
                    </p>
                  </div>
                )}
                {order.paymentStatus === 'paid' && (
                  <div className="mt-4 bg-[#34C759]/10 border border-[#34C759]/20 p-3 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4 text-[#34C759] flex-shrink-0" />
                    <p className="text-xs text-[#34C759] font-semibold">
                      Bitcoin payment received and confirmed. Your order is being processed.
                    </p>
                  </div>
                )}
              </div>

              {/* Tracking */}
              {order.trackingNumber && (
                <div className="bg-[#34C759]/10 border border-[#34C759]/20 p-4">
                  <p className="text-xs text-[#34C759] font-bold mb-1">TRACKING INFO</p>
                  <p className="text-white font-mono">{order.carrier}: {order.trackingNumber}</p>
                  <a
                    href={(TRACKING_URLS[order.carrier] || TRACKING_URLS.USPS)(order.trackingNumber)}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-block mt-2 text-sm text-[#34C759] underline hover:no-underline"
                  >
                    Track on {order.carrier} website
                  </a>
                </div>
              )}

              {/* Items */}
              <div className="bg-[#0A0A0A] border border-white/10 p-4">
                <p className="text-xs text-[#A1A1AA] uppercase mb-3">Items</p>
                <div className="divide-y divide-white/5">
                  {order.items?.map((item, i) => (
                    <div key={i} className="flex justify-between py-2 text-sm">
                      <span className="text-white">{item.name} {item.dosage && `(${item.dosage})`}</span>
                      <span className="text-[#A1A1AA]">x{item.quantity}</span>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default OrderTrackingPage;
