import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Package, MapPin, User, LogOut, Plus, Trash2, ChevronDown, ChevronUp, Truck, Star, Send, Award, Gift, RefreshCw } from 'lucide-react';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { useCustomerAuth } from '../context/CustomerAuthContext';
import { useCart } from '../context/CartContext';
import { individualProducts, bulkOnlyProducts, getAllProducts } from '../data/products';
import { getProductImage } from '../data/productImages';
import { SEOHead } from '../components/SEOHead';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const STATUS_COLORS = {
  pending: 'bg-[#FF9500]/20 text-[#FF9500]',
  processing: 'bg-[#007AFF]/20 text-[#007AFF]',
  shipped: 'bg-[#34C759]/20 text-[#34C759]',
  completed: 'bg-[#34C759]/20 text-[#34C759]',
  cancelled: 'bg-[#FF3B30]/20 text-[#FF3B30]',
};

export const AccountPage = () => {
  const { token, customer, logout, loading: authLoading } = useCustomerAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const allProducts = [...individualProducts, ...bulkOnlyProducts];
  const [tab, setTab] = useState('orders');
  const [orders, setOrders] = useState([]);
  const [profile, setProfile] = useState(null);
  const [expandedOrder, setExpandedOrder] = useState(null);
  const [editProfile, setEditProfile] = useState(false);
  const [profileForm, setProfileForm] = useState({});
  const [addressForm, setAddressForm] = useState({ label: '', address: '', city: '', state: '', zipCode: '' });
  const [showAddressForm, setShowAddressForm] = useState(false);
  const [myReviews, setMyReviews] = useState([]);
  const [reviewForm, setReviewForm] = useState({ rating: 5, text: '', productId: '', productName: '' });
  const [reviewMsg, setReviewMsg] = useState('');
  const [loyalty, setLoyalty] = useState({ points: 0, transactions: [], settings: {} });
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  useEffect(() => {
    if (!authLoading && !token) { navigate('/auth'); return; }
    if (!token) return;
    fetch(`${BACKEND_URL}/api/auth/orders`, { headers })
      .then(r => r.json())
      .then(d => setOrders(d.orders || []));
    fetch(`${BACKEND_URL}/api/auth/me`, { headers })
      .then(r => r.json())
      .then(d => { setProfile(d); setProfileForm({ firstName: d.firstName, lastName: d.lastName, phone: d.phone || '' }); });
    fetch(`${BACKEND_URL}/api/auth/reviews`, { headers })
      .then(r => r.json())
      .then(d => setMyReviews(d.reviews || []));
    fetch(`${BACKEND_URL}/api/auth/loyalty`, { headers })
      .then(r => r.json())
      .then(d => setLoyalty(d))
      .catch(() => {});
  }, [token]);

  const updateProfile = async () => {
    const res = await fetch(`${BACKEND_URL}/api/auth/me`, { method: 'PATCH', headers, body: JSON.stringify(profileForm) });
    if (res.ok) { setProfile(await res.json()); setEditProfile(false); }
  };

  const addAddress = async () => {
    if (!addressForm.address || !addressForm.city) return;
    await fetch(`${BACKEND_URL}/api/auth/addresses`, { method: 'POST', headers, body: JSON.stringify(addressForm) });
    setAddressForm({ label: '', address: '', city: '', state: '', zipCode: '' });
    setShowAddressForm(false);
    const res = await fetch(`${BACKEND_URL}/api/auth/me`, { headers });
    setProfile(await res.json());
  };

  const deleteAddress = async (id) => {
    await fetch(`${BACKEND_URL}/api/auth/addresses/${id}`, { method: 'DELETE', headers });
    const res = await fetch(`${BACKEND_URL}/api/auth/me`, { headers });
    setProfile(await res.json());
  };

  const handleLogout = () => { logout(); navigate('/'); };

  const submitReview = async () => {
    if (!reviewForm.text.trim()) return;
    if (!reviewForm.productId) { setReviewMsg('Please select a product'); return; }
    setReviewMsg('');
    // Use fresh headers with current token
    const currentHeaders = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
    try {
      const res = await fetch(`${BACKEND_URL}/api/reviews`, { method: 'POST', headers: currentHeaders, body: JSON.stringify(reviewForm) });
      const data = await res.json();
      if (res.ok) {
        setReviewForm({ rating: 5, text: '', productId: '', productName: '' });
        setReviewMsg('Review submitted! Thank you.');
        const r = await fetch(`${BACKEND_URL}/api/auth/reviews`, { headers: currentHeaders });
        const reviewsData = await r.json();
        setMyReviews(reviewsData.reviews || []);
      } else {
        setReviewMsg(data.detail || 'Error submitting review');
      }
    } catch (err) {
      setReviewMsg('Error submitting review. Please try again.');
    }
  };

  const tabs = [
    { id: 'orders', label: 'Orders', icon: Package },
    { id: 'loyalty', label: 'Loyalty', icon: Award },
    { id: 'reviews', label: 'Reviews', icon: Star },
    { id: 'addresses', label: 'Addresses', icon: MapPin },
    { id: 'profile', label: 'Profile', icon: User },
  ];

  return (
    <div className="min-h-screen py-12 px-4" data-testid="account-page">
      <SEOHead path="/account" />
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-white">My Account</h1>
            <p className="text-sm text-[#A1A1AA]">{customer?.email}</p>
          </div>
          <Button variant="ghost" onClick={handleLogout} className="text-[#FF3B30]" data-testid="customer-logout-btn">
            <LogOut className="w-4 h-4 mr-2" /> Sign Out
          </Button>
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-6 border-b border-white/10">
          {tabs.map(t => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`flex items-center gap-2 px-4 py-2.5 text-sm transition-colors border-b-2 -mb-px ${
                tab === t.id ? 'text-white border-[#FF3B30]' : 'text-[#A1A1AA] border-transparent hover:text-white'
              }`}
              data-testid={`tab-${t.id}`}
            >
              <t.icon className="w-4 h-4" /> {t.label}
            </button>
          ))}
        </div>

        {/* Orders */}
        {tab === 'orders' && (
          <div className="space-y-3" data-testid="orders-section">
            {orders.length === 0 ? (
              <div className="bg-[#0A0A0A] border border-white/10 p-8 text-center">
                <Package className="w-8 h-8 text-[#52525B] mx-auto mb-3" />
                <p className="text-[#A1A1AA] mb-4">No orders yet</p>
                <Link to="/shop"><Button className="bg-[#FF3B30] hover:bg-[#D62F24] rounded-none">Shop Now</Button></Link>
              </div>
            ) : orders.map(order => (
              <div key={order.orderId} className="bg-[#0A0A0A] border border-white/10">
                <button
                  onClick={() => setExpandedOrder(expandedOrder === order.orderId ? null : order.orderId)}
                  className="w-full flex items-center justify-between p-4 text-left hover:bg-white/[0.02]"
                >
                  <div className="flex items-center gap-4 flex-wrap">
                    <span className="text-sm font-bold text-[#FF3B30] font-mono">{order.orderId}</span>
                    <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${STATUS_COLORS[order.status] || ''}`}>{order.status}</span>
                    <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${order.paymentStatus === 'paid' ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF9500]/20 text-[#FF9500]'}`}>
                      {order.paymentStatus === 'paid' ? 'Paid' : 'Awaiting Payment'}
                    </span>
                    <span className="text-sm font-semibold text-white">${order.total?.toFixed(2)}</span>
                    <span className="text-xs text-[#52525B]">{order.createdAt?.slice(0, 10)}</span>
                  </div>
                  {expandedOrder === order.orderId ? <ChevronUp className="w-4 h-4 text-[#52525B]" /> : <ChevronDown className="w-4 h-4 text-[#52525B]" />}
                </button>
                {expandedOrder === order.orderId && (
                  <div className="border-t border-white/10 p-4">
                    <div className="space-y-2 mb-3">
                      {order.items?.map((item, i) => (
                        <div key={i} className="flex justify-between text-sm">
                          <span className="text-white">{item.name} ({item.dosage})</span>
                          <span className="text-[#A1A1AA]">${item.price?.toFixed(2)}</span>
                        </div>
                      ))}
                    </div>
                    {order.trackingNumber && (
                      <div className="bg-[#34C759]/10 border border-[#34C759]/20 p-3 mt-3">
                        <Truck className="w-4 h-4 text-[#34C759] inline mr-2" />
                        <span className="text-sm text-white">{order.carrier}: {order.trackingNumber}</span>
                      </div>
                    )}
                    <Button
                      size="sm"
                      variant="outline"
                      className="border-[#FF3B30]/30 text-[#FF3B30] hover:bg-[#FF3B30]/10 rounded-none mt-3 h-8 text-xs"
                      data-testid={`reorder-${order.orderId}`}
                      onClick={() => {
                        let added = 0;
                        order.items?.forEach(item => {
                          const found = allProducts.find(p => p.name === item.name);
                          if (found) {
                            const isBulk = item.isBulk || false;
                            addToCart({ ...found, image: getProductImage(found.id).url }, item.quantity || 1, isBulk, isBulk ? found.bulkQty || 10 : 1);
                            added++;
                          }
                        });
                        if (added > 0) navigate('/cart');
                      }}
                    >
                      <RefreshCw className="w-3 h-3 mr-1.5" /> Reorder
                    </Button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Loyalty */}
        {tab === 'loyalty' && (
          <div data-testid="loyalty-section">
            {/* Tier & Points Balance Card */}
            <div className="bg-gradient-to-br from-[#FF3B30]/10 to-[#FF9500]/10 border border-[#FF3B30]/20 p-6 mb-6">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-3">
                  <Award className="w-6 h-6 text-[#FF9500]" />
                  <h2 className="text-lg font-bold text-white">Loyalty Points</h2>
                </div>
                {loyalty.tier && (
                  <span
                    className="px-3 py-1 text-xs font-bold uppercase tracking-wider border"
                    style={{ color: loyalty.tier.color, borderColor: loyalty.tier.color, backgroundColor: `${loyalty.tier.color}15` }}
                    data-testid="loyalty-tier-badge"
                  >
                    {loyalty.tier.name} {loyalty.tier.multiplier > 1 ? `(${loyalty.tier.multiplier}x)` : ''}
                  </span>
                )}
              </div>
              <p className="text-4xl font-bold text-[#FF9500] mb-1" data-testid="loyalty-balance">
                {(loyalty.points || 0).toLocaleString()}
              </p>
              <p className="text-sm text-[#A1A1AA]">
                {loyalty.settings?.redemptionRate
                  ? `Worth $${((loyalty.points || 0) / loyalty.settings.redemptionRate).toFixed(2)} in discounts`
                  : 'Points balance'}
              </p>
              <div className="mt-2 flex items-center gap-4">
                <div className="bg-white/5 border border-white/10 px-3 py-1.5" data-testid="lifetime-points-display">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider">Lifetime Points Earned</p>
                  <p className="text-sm font-bold text-white">{(loyalty.lifetimePoints || 0).toLocaleString()}</p>
                </div>
              </div>
              {loyalty.nextTier && (
                <div className="mt-3">
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="text-[#A1A1AA]">
                      {loyalty.nextTier.minPoints - (loyalty.lifetimePoints || 0)} pts to <span style={{ color: loyalty.nextTier.color }} className="font-bold">{loyalty.nextTier.name}</span>
                    </span>
                    <span className="text-[#52525B]">{loyalty.lifetimePoints || 0}/{loyalty.nextTier.minPoints}</span>
                  </div>
                  <div className="w-full h-1.5 bg-white/10 overflow-hidden">
                    <div
                      className="h-full transition-all duration-500"
                      style={{
                        width: `${Math.min(100, ((loyalty.lifetimePoints || 0) / loyalty.nextTier.minPoints) * 100)}%`,
                        backgroundColor: loyalty.nextTier.color,
                      }}
                    />
                  </div>
                </div>
              )}
              {loyalty.settings?.enabled === false && (
                <p className="text-xs text-[#FF9500] mt-2">Loyalty program is currently paused</p>
              )}
            </div>

            {/* Tiers Overview */}
            {loyalty.tiers && loyalty.tiers.length > 0 && (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
                {loyalty.tiers.map(t => {
                  const isActive = loyalty.tier?.name === t.name;
                  return (
                    <div
                      key={t.name}
                      className={`p-3 border text-center ${isActive ? 'border-opacity-60' : 'border-white/5 opacity-50'}`}
                      style={isActive ? { borderColor: t.color, backgroundColor: `${t.color}10` } : {}}
                      data-testid={`tier-card-${t.name.toLowerCase()}`}
                    >
                      <p className="text-xs font-bold uppercase tracking-wider mb-1" style={{ color: t.color }}>{t.name}</p>
                      <p className="text-lg font-bold text-white">{t.multiplier}x</p>
                      <p className="text-[10px] text-[#52525B]">{t.minPoints}+ pts</p>
                    </div>
                  );
                })}
              </div>
            )}

            {/* How It Works */}
            <div className="bg-[#0A0A0A] border border-white/10 p-5 mb-6">
              <h3 className="text-sm font-bold text-white mb-3 flex items-center gap-2">
                <Gift className="w-4 h-4 text-[#FF3B30]" /> How It Works
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div className="text-[#A1A1AA]">
                  <span className="text-white font-semibold block mb-0.5">Earn</span>
                  {loyalty.settings?.pointsPerDollar
                    ? `${loyalty.settings.pointsPerDollar} point${loyalty.settings.pointsPerDollar !== 1 ? 's' : ''} per $1 spent`
                    : '1 point per $1 spent'}
                </div>
                <div className="text-[#A1A1AA]">
                  <span className="text-white font-semibold block mb-0.5">Redeem</span>
                  {loyalty.settings?.redemptionRate
                    ? `${loyalty.settings.redemptionRate} points = $1 discount`
                    : '100 points = $1 discount'}
                </div>
                <div className="text-[#A1A1AA]">
                  <span className="text-white font-semibold block mb-0.5">Minimum</span>
                  {loyalty.settings?.minRedemption
                    ? `${loyalty.settings.minRedemption} points to redeem`
                    : '100 points to redeem'}
                </div>
              </div>
            </div>

            {/* Transaction History */}
            <h3 className="text-base font-semibold text-white mb-3">Points History</h3>
            {(!loyalty.transactions || loyalty.transactions.length === 0) ? (
              <p className="text-[#A1A1AA] text-sm">No points activity yet. Place an order to earn points!</p>
            ) : (
              <div className="space-y-2">
                {loyalty.transactions.map(tx => (
                  <div key={tx.id} className="bg-[#0A0A0A] border border-white/10 p-3 flex items-center justify-between">
                    <div>
                      <p className="text-sm text-white">{tx.note}</p>
                      <p className="text-xs text-[#52525B]">{tx.createdAt?.slice(0, 10)}</p>
                    </div>
                    <span className={`font-bold text-sm ${tx.points > 0 ? 'text-[#34C759]' : 'text-[#FF3B30]'}`} data-testid={`tx-${tx.id}`}>
                      {tx.points > 0 ? '+' : ''}{tx.points}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Reviews */}
        {tab === 'reviews' && (
          <div data-testid="reviews-section">
            {/* Submit Review */}
            <div className="bg-[#0A0A0A] border border-white/10 p-5 mb-6">
              <h2 className="text-base font-semibold text-white mb-3">Leave a Review</h2>
              {/* Product Selector */}
              <div className="mb-3">
                <label className="text-xs text-[#A1A1AA] block mb-1">Select Product</label>
                <select
                  value={reviewForm.productId}
                  onChange={e => {
                    const p = getAllProducts().find(pr => pr.id === e.target.value);
                    setReviewForm(f => ({ ...f, productId: e.target.value, productName: p ? `${p.name} ${p.dosage}` : '' }));
                  }}
                  className="w-full bg-[#1C1C1E] border border-white/10 text-white text-sm h-10 px-3 focus:outline-none focus:border-[#FF3B30]"
                  data-testid="review-product-select"
                >
                  <option value="">Choose a product...</option>
                  {getAllProducts().map(p => (
                    <option key={p.id} value={p.id}>{p.name} — {p.dosage}</option>
                  ))}
                </select>
              </div>
              <div className="flex items-center gap-2 mb-3">
                <span className="text-sm text-[#A1A1AA]">Rating:</span>
                {[1,2,3,4,5].map(i => (
                  <button key={i} onClick={() => setReviewForm(p => ({ ...p, rating: i }))} data-testid={`star-${i}`}>
                    <Star className={`w-5 h-5 ${i <= reviewForm.rating ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                  </button>
                ))}
              </div>
              <Textarea
                placeholder="Share your experience with Red Pepper Labs..."
                value={reviewForm.text}
                onChange={e => setReviewForm(p => ({ ...p, text: e.target.value }))}
                className="bg-[#1C1C1E] border-white/10 rounded-none text-white mb-3 min-h-[80px]"
                data-testid="review-text-input"
              />
              <div className="flex items-center gap-3">
                <Button size="sm" onClick={submitReview} className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none" data-testid="submit-review-btn">
                  <Send className="w-3.5 h-3.5 mr-1.5" /> Submit Review
                </Button>
                {reviewMsg && <span className={`text-sm ${reviewMsg.includes('Error') ? 'text-[#FF3B30]' : 'text-[#34C759]'}`}>{reviewMsg}</span>}
              </div>
            </div>

            {/* My Reviews */}
            <h2 className="text-base font-semibold text-white mb-3">My Reviews</h2>
            {myReviews.length === 0 ? (
              <p className="text-[#A1A1AA] text-sm">You haven't submitted any reviews yet.</p>
            ) : (
              <div className="space-y-2">
                {myReviews.map(r => (
                  <div key={r.id} className="bg-[#0A0A0A] border border-white/10 p-4">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="flex gap-0.5">
                        {[1,2,3,4,5].map(i => (
                          <Star key={i} className={`w-3.5 h-3.5 ${i <= r.rating ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                        ))}
                      </div>
                      {r.productName && <span className="text-xs text-[#FF3B30] font-semibold">{r.productName}</span>}
                      {r.verifiedPurchase && (
                        <span className="bg-[#34C759]/15 text-[#34C759] text-[9px] font-bold uppercase px-1.5 py-0.5 tracking-wider" data-testid="verified-badge">Verified Buyer</span>
                      )}
                      <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${r.status === 'active' ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF9500]/20 text-[#FF9500]'}`}>{r.status}</span>
                      <span className="text-xs text-[#52525B]">{r.createdAt?.slice(0, 10)}</span>
                    </div>
                    <p className="text-sm text-[#D4D4D8]">{r.text}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Addresses */}
        {tab === 'addresses' && (
          <div data-testid="addresses-section">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold text-white">Saved Addresses</h2>
              <Button size="sm" onClick={() => setShowAddressForm(!showAddressForm)} className="bg-[#FF3B30] hover:bg-[#D62F24] rounded-none" data-testid="add-address-btn">
                <Plus className="w-4 h-4 mr-1" /> Add Address
              </Button>
            </div>
            {showAddressForm && (
              <div className="bg-[#0A0A0A] border border-white/10 p-4 mb-4 space-y-3" data-testid="address-form">
                <Input placeholder="Label (e.g., Home, Lab)" value={addressForm.label} onChange={e => setAddressForm(p => ({ ...p, label: e.target.value }))} className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                <Input placeholder="Street address" value={addressForm.address} onChange={e => setAddressForm(p => ({ ...p, address: e.target.value }))} className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" data-testid="address-street" />
                <div className="grid grid-cols-3 gap-3">
                  <Input placeholder="City" value={addressForm.city} onChange={e => setAddressForm(p => ({ ...p, city: e.target.value }))} className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                  <Input placeholder="State" value={addressForm.state} onChange={e => setAddressForm(p => ({ ...p, state: e.target.value }))} className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                  <Input placeholder="ZIP" value={addressForm.zipCode} onChange={e => setAddressForm(p => ({ ...p, zipCode: e.target.value }))} className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                </div>
                <Button size="sm" onClick={addAddress} className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none" data-testid="save-address-btn">Save Address</Button>
              </div>
            )}
            {profile?.addresses?.length === 0 && !showAddressForm && (
              <p className="text-[#A1A1AA] text-sm">No saved addresses yet.</p>
            )}
            <div className="space-y-2">
              {profile?.addresses?.map(addr => (
                <div key={addr.id} className="bg-[#0A0A0A] border border-white/10 p-4 flex justify-between items-start">
                  <div>
                    {addr.label && <p className="text-xs text-[#FF3B30] font-bold uppercase mb-1">{addr.label}</p>}
                    <p className="text-sm text-white">{addr.address}</p>
                    <p className="text-sm text-[#A1A1AA]">{addr.city}, {addr.state} {addr.zipCode}</p>
                  </div>
                  <button onClick={() => deleteAddress(addr.id)} className="text-[#52525B] hover:text-[#FF3B30]">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Profile */}
        {tab === 'profile' && profile && (
          <div className="bg-[#0A0A0A] border border-white/10 p-6" data-testid="profile-section">
            {!editProfile ? (
              <div>
                <div className="space-y-3 mb-6">
                  <div><p className="text-xs text-[#A1A1AA]">Name</p><p className="text-white">{profile.firstName} {profile.lastName}</p></div>
                  <div><p className="text-xs text-[#A1A1AA]">Email</p><p className="text-white">{profile.email}</p></div>
                  <div><p className="text-xs text-[#A1A1AA]">Phone</p><p className="text-white">{profile.phone || 'Not set'}</p></div>
                  <div><p className="text-xs text-[#A1A1AA]">Member since</p><p className="text-white">{profile.createdAt?.slice(0, 10)}</p></div>
                </div>
                <Button size="sm" onClick={() => setEditProfile(true)} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none" data-testid="edit-profile-btn">Edit Profile</Button>
              </div>
            ) : (
              <div className="space-y-3">
                <Input value={profileForm.firstName} onChange={e => setProfileForm(p => ({ ...p, firstName: e.target.value }))} placeholder="First name" className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                <Input value={profileForm.lastName} onChange={e => setProfileForm(p => ({ ...p, lastName: e.target.value }))} placeholder="Last name" className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                <Input value={profileForm.phone} onChange={e => setProfileForm(p => ({ ...p, phone: e.target.value }))} placeholder="Phone" className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white" />
                <div className="flex gap-2">
                  <Button size="sm" onClick={updateProfile} className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none" data-testid="save-profile-btn">Save</Button>
                  <Button size="sm" onClick={() => setEditProfile(false)} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none">Cancel</Button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default AccountPage;
