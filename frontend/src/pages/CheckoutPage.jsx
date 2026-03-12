import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { 
  ShoppingCart, 
  Truck, 
  CreditCard, 
  AlertTriangle, 
  CheckCircle2,
  ArrowLeft,
  Loader2,
  Info,
  Copy,
  Check,
  RefreshCw,
  Bitcoin,
  Wallet
} from 'lucide-react';
import StripePaymentForm from '../components/StripePaymentForm';
import { useCart } from '../context/CartContext';
import { useCustomerAuth } from '../context/CustomerAuthContext';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../components/ui/tooltip';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { Checkbox } from '../components/ui/checkbox';
import ProductImage from '../components/ProductImage';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const US_STATES = [
  'Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut',
  'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa',
  'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts', 'Michigan',
  'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire',
  'New Jersey', 'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio',
  'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota',
  'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia',
  'Wisconsin', 'Wyoming'
];

export const CheckoutPage = () => {
  const navigate = useNavigate();
  const { items, getSubtotal, getShipping, getTotal, clearCart, SHIPPING_RATE, FREE_SHIPPING_THRESHOLD } = useCart();
  const { token } = useCustomerAuth();
  
  const [formData, setFormData] = useState({
    email: '',
    firstName: '',
    lastName: '',
    address: '',
    apartment: '',
    city: '',
    state: '',
    zipCode: '',
    phone: '',
    researchConfirm: false,
    termsAgree: false
  });
  
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [orderComplete, setOrderComplete] = useState(false);
  const [orderId, setOrderId] = useState('');
  const [btcPayment, setBtcPayment] = useState(null);
  const [copied, setCopied] = useState('');
  const [refreshingPrice, setRefreshingPrice] = useState(false);
  const [orderTotal, setOrderTotal] = useState(0);
  const [promoCode, setPromoCode] = useState('');
  const [promoResult, setPromoResult] = useState(null);
  const [promoError, setPromoError] = useState('');
  const [promoLoading, setPromoLoading] = useState(false);
  const [loyaltyPoints, setLoyaltyPoints] = useState(0);
  const [loyaltySettings, setLoyaltySettings] = useState(null);
  const [loyaltyRedeem, setLoyaltyRedeem] = useState(0);
  const [loyaltyDiscount, setLoyaltyDiscount] = useState(0);
  const [loyaltyError, setLoyaltyError] = useState('');
  const [paymentMethod, setPaymentMethod] = useState('stripe');
  const [stripeStep, setStripeStep] = useState(false);

  // Fetch loyalty points if logged in
  useEffect(() => {
    if (!token) return;
    const headers = { Authorization: `Bearer ${token}` };
    fetch(`${BACKEND_URL}/api/auth/loyalty`, { headers })
      .then(r => r.ok ? r.json() : null)
      .then(data => {
        if (data) {
          setLoyaltyPoints(data.points || 0);
          setLoyaltySettings(data.settings);
        }
      })
      .catch(() => {});
  }, [token]);

  // Save abandoned cart when email is entered
  const saveAbandonedCart = async () => {
    const email = formData.email.trim();
    if (!email || items.length === 0) return;
    try {
      await fetch(`${BACKEND_URL}/api/cart/abandon`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          items: items.map(i => ({ name: i.name, dosage: i.dosage, price: i.price, quantity: i.quantity })),
          subtotal: getSubtotal(),
        }),
      });
    } catch { /* silent */ }
  };

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: '' }));
    }
  };

  const applyPromoCode = async () => {
    if (!promoCode.trim()) return;
    setPromoError('');
    setPromoResult(null);
    setPromoLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/promo-codes/validate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: promoCode.trim(), subtotal: getSubtotal() }),
      });
      if (res.ok) {
        const result = await res.json();
        setPromoResult(result);
        // Track partner click if this is a partner promo code
        fetch(`${BACKEND_URL}/api/partners/track-click`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ promoCode: promoCode.trim() }),
        }).catch(() => {});
      } else {
        const data = await res.json();
        setPromoError(data.detail || 'Invalid code');
      }
    } catch {
      setPromoError('Failed to validate');
    } finally {
      setPromoLoading(false);
    }
  };

  const getFinalTotal = () => {
    const promoDisc = promoResult?.discount || 0;
    return Math.max(0, getTotal() - promoDisc - loyaltyDiscount);
  };

  const applyLoyaltyPoints = async () => {
    if (!token || loyaltyRedeem <= 0) return;
    setLoyaltyError('');
    try {
      const res = await fetch(`${BACKEND_URL}/api/loyalty/redeem`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ points: loyaltyRedeem }),
      });
      if (res.ok) {
        const data = await res.json();
        setLoyaltyDiscount(data.discount);
      } else {
        const err = await res.json();
        setLoyaltyError(err.detail || 'Cannot redeem points');
        setLoyaltyDiscount(0);
      }
    } catch {
      setLoyaltyError('Failed to apply points');
    }
  };

  const removeLoyaltyDiscount = () => {
    setLoyaltyDiscount(0);
    setLoyaltyRedeem(0);
    setLoyaltyError('');
  };

  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.email) newErrors.email = 'Email is required';
    else if (!/\S+@\S+\.\S+/.test(formData.email)) newErrors.email = 'Invalid email';
    
    if (!formData.firstName) newErrors.firstName = 'First name is required';
    if (!formData.lastName) newErrors.lastName = 'Last name is required';
    if (!formData.address) newErrors.address = 'Address is required';
    if (!formData.city) newErrors.city = 'City is required';
    if (!formData.state) newErrors.state = 'State is required';
    if (!formData.zipCode) newErrors.zipCode = 'ZIP code is required';
    if (!formData.phone) newErrors.phone = 'Phone is required';
    if (!formData.researchConfirm) newErrors.researchConfirm = 'You must confirm research use';
    if (!formData.termsAgree) newErrors.termsAgree = 'You must agree to terms';
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) return;
    
    setIsSubmitting(true);
    
    try {
      // Create order in database
      const orderData = {
        customer: {
          email: formData.email,
          firstName: formData.firstName,
          lastName: formData.lastName,
          phone: formData.phone
        },
        shipping: {
          address: formData.address,
          apartment: formData.apartment,
          city: formData.city,
          state: formData.state,
          zipCode: formData.zipCode
        },
        items: items.map(item => ({
          productId: item.id,
          name: item.name,
          dosage: item.dosage,
          price: item.price,
          quantity: item.quantity,
          isBulk: item.isBulk,
          bulkQty: item.bulkQty
        })),
        subtotal: getSubtotal(),
        shippingCost: getShipping(),
        total: getFinalTotal(),
        promoCode: promoResult ? promoResult.code : null,
        loyaltyPointsUsed: loyaltyDiscount > 0 ? loyaltyRedeem : 0,
        paymentMethod,
      };
      
      const response = await fetch(`${BACKEND_URL}/api/orders`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(orderData)
      });
      
      const result = await response.json();
      
      if (response.ok) {
        setOrderId(result.orderId);
        setOrderTotal(result.total || getFinalTotal());
        setBtcPayment(result.btcPayment || null);
        if (paymentMethod === 'stripe') {
          setStripeStep(true);
        } else {
          setOrderComplete(true);
        }
        clearCart();
        // Mark abandoned cart as converted
        fetch(`${BACKEND_URL}/api/cart/convert`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email: formData.email }),
        }).catch(() => {});
      } else {
        throw new Error(result.detail || 'Failed to create order');
      }
    } catch (error) {
      console.error('Order error:', error);
      setErrors({ submit: 'Failed to process order. Please try again.' });
    } finally {
      setIsSubmitting(false);
    }
  };

  const copyToClipboard = (text, field) => {
    navigator.clipboard.writeText(text).then(() => {
      setCopied(field);
      setTimeout(() => setCopied(''), 2000);
    });
  };

  const refreshBtcPrice = async () => {
    setRefreshingPrice(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/orders/${orderId}/retry-payment`, { method: 'POST' });
      if (res.ok) {
        const data = await res.json();
        if (data.btcPayment) setBtcPayment(data.btcPayment);
      }
    } catch { /* silent */ }
    setRefreshingPrice(false);
  };

  // Redirect if cart is empty (unless order is complete or in stripe step)
  if (items.length === 0 && !orderComplete && !stripeStep) {
    return (
      <div className="min-h-screen py-12" data-testid="checkout-page">
        <div className="max-w-2xl mx-auto px-4 text-center">
          <ShoppingCart className="w-20 h-20 text-[#52525B] mx-auto mb-6" />
          <h2 className="text-2xl font-bold text-white mb-4">Your cart is empty</h2>
          <Button
            onClick={() => navigate('/shop')}
            className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none"
          >
            Browse Products
          </Button>
        </div>
      </div>
    );
  }

  // Stripe payment step — show Stripe Elements form after order is created
  if (stripeStep && orderId && orderTotal) {
    return (
      <div className="min-h-screen py-12" data-testid="stripe-payment-step">
        <div className="max-w-xl mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#0A0A0A] border border-white/10 p-8"
          >
            <div className="w-16 h-16 bg-[#FF3B30]/20 rounded-full flex items-center justify-center mx-auto mb-5">
              <CreditCard className="w-8 h-8 text-[#FF3B30]" />
            </div>
            
            <h1 className="text-2xl font-bold text-white text-center mb-1">Complete Payment</h1>
            <p className="text-[#A1A1AA] text-center mb-6">
              Order <span className="text-white font-semibold">#{orderId}</span> &mdash; 
              Total: <span className="text-[#FF3B30] font-semibold">${orderTotal.toFixed(2)}</span>
            </p>

            <StripePaymentForm
              amount={orderTotal}
              orderId={orderId}
              customerEmail={formData.email}
              customerName={`${formData.firstName} ${formData.lastName}`}
              shipping={{
                address: formData.address,
                apartment: formData.apartment,
                city: formData.city,
                state: formData.state,
                zipCode: formData.zipCode,
              }}
              onSuccess={() => {
                setStripeStep(false);
                setOrderComplete(true);
              }}
              onError={(err) => console.error('Payment error:', err)}
            />

            <p className="text-xs text-[#52525B] text-center mt-6">
              Secure payment powered by Stripe. Your card details are never stored on our servers.
            </p>
          </motion.div>
        </div>
      </div>
    );
  }

  // Order complete screen — BTC Payment
  if (orderComplete && paymentMethod === 'btc') {
    return (
      <div className="min-h-screen py-12" data-testid="order-complete">
        <div className="max-w-2xl mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#0A0A0A] border border-white/10 p-8"
          >
            <div className="w-16 h-16 bg-[#FF9500]/20 rounded-full flex items-center justify-center mx-auto mb-5">
              <CheckCircle2 className="w-8 h-8 text-[#FF9500]" />
            </div>
            
            <h1 className="text-2xl font-bold text-white text-center mb-1">Order Received!</h1>
            <p className="text-[#A1A1AA] text-center mb-6">
              Order <span className="text-white font-semibold">#{orderId}</span> &mdash; Send Bitcoin to complete your purchase.
            </p>

            {btcPayment ? (
              <div className="space-y-5">
                {/* QR Code */}
                <div className="flex justify-center">
                  <div className="bg-[#0A0A0A] p-2 border border-white/10 inline-block">
                    <img
                      src={`data:image/png;base64,${btcPayment.qrCode}`}
                      alt="Bitcoin Payment QR"
                      className="w-48 h-48"
                      data-testid="btc-qr-code"
                    />
                  </div>
                </div>

                {/* BTC Amount */}
                <div className="bg-[#1C1C1E] border border-[#FF9500]/20 p-4">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">Send Exactly</p>
                  <div className="flex items-center justify-between">
                    <span className="text-2xl font-bold text-[#FF9500] font-mono" data-testid="btc-amount">
                      {btcPayment.btcAmount} BTC
                    </span>
                    <button
                      onClick={() => copyToClipboard(String(btcPayment.btcAmount), 'amount')}
                      className="flex items-center gap-1 text-xs text-[#A1A1AA] hover:text-white transition-colors px-2 py-1 border border-white/10"
                      data-testid="copy-btc-amount-btn"
                    >
                      {copied === 'amount' ? <Check className="w-3 h-3 text-[#34C759]" /> : <Copy className="w-3 h-3" />}
                      {copied === 'amount' ? 'Copied' : 'Copy'}
                    </button>
                  </div>
                  <p className="text-xs text-[#52525B] mt-1">
                    ≈ ${btcPayment.usdAmount.toFixed(2)} USD @ ${btcPayment.btcPrice.toLocaleString()}/BTC
                  </p>
                </div>

                {/* BTC Address */}
                <div className="bg-[#1C1C1E] border border-white/10 p-4">
                  <p className="text-[10px] text-[#52525B] uppercase tracking-wider mb-1">To Address</p>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm text-white font-mono break-all" data-testid="btc-address">
                      {btcPayment.address}
                    </span>
                    <button
                      onClick={() => copyToClipboard(btcPayment.address, 'address')}
                      className="flex items-center gap-1 text-xs text-[#A1A1AA] hover:text-white transition-colors px-2 py-1 border border-white/10 flex-shrink-0"
                      data-testid="copy-btc-address-btn"
                    >
                      {copied === 'address' ? <Check className="w-3 h-3 text-[#34C759]" /> : <Copy className="w-3 h-3" />}
                      {copied === 'address' ? 'Copied' : 'Copy'}
                    </button>
                  </div>
                </div>

                {/* Refresh Price */}
                <button
                  onClick={refreshBtcPrice}
                  disabled={refreshingPrice}
                  className="flex items-center gap-2 text-xs text-[#A1A1AA] hover:text-white transition-colors mx-auto"
                  data-testid="refresh-btc-price-btn"
                >
                  <RefreshCw className={`w-3 h-3 ${refreshingPrice ? 'animate-spin' : ''}`} />
                  Refresh BTC price
                </button>

                {/* Instructions */}
                <div className="bg-[#1C1C1E] border border-white/10 p-4 space-y-2 text-sm text-[#A1A1AA]">
                  <p className="text-white font-semibold text-xs uppercase tracking-wider mb-2">Payment Instructions</p>
                  <p>1. Open your Bitcoin wallet app</p>
                  <p>2. Scan the QR code or copy the address above</p>
                  <p>3. Send the <span className="text-[#FF9500] font-semibold">exact BTC amount</span> shown</p>
                  <p>4. <span className="text-white font-semibold">Take a screenshot</span> of your completed transaction</p>
                  <p>5. Email the screenshot to <a href={`mailto:support@redpep.shop?subject=BTC Payment - Order ${orderId}&body=Order ID: ${orderId}%0ABTC Amount: ${btcPayment?.btcAmount || ''}%0A%0APlease find my transaction screenshot attached.`} className="text-[#FF3B30] hover:underline font-semibold">support@redpep.shop</a> with your order number</p>
                  <div className="mt-3 pt-3 border-t border-white/10 bg-[#FF9500]/5 -mx-4 -mb-4 p-4">
                    <p className="text-[#FF9500] text-xs font-semibold mb-1">Why send a screenshot?</p>
                    <p className="text-[11px] text-[#A1A1AA]">
                      This helps us verify and match your payment quickly, especially if multiple orders are placed around the same time. 
                      Your order will be processed once payment is confirmed (typically within 24 hours).
                    </p>
                  </div>
                </div>
              </div>
            ) : (
              /* Fallback if BTC payment info couldn't be generated */
              <div className="bg-[#1C1C1E] border border-white/10 p-6 text-center">
                <p className="text-white font-semibold mb-2">Order Total: ${orderTotal.toFixed(2)}</p>
                <p className="text-sm text-[#A1A1AA] mb-4">
                  Send Bitcoin to: <span className="text-white font-mono text-xs">3PovuoNcr7rVcY5xqehLr32acjLATcXED7</span>
                </p>
                <button
                  onClick={refreshBtcPrice}
                  disabled={refreshingPrice}
                  className="text-xs text-[#FF9500] hover:underline flex items-center gap-1 mx-auto"
                >
                  <RefreshCw className={`w-3 h-3 ${refreshingPrice ? 'animate-spin' : ''}`} />
                  Get exact BTC amount
                </button>
              </div>
            )}
            
            <div className="flex items-center justify-between mt-6 pt-4 border-t border-white/10">
              <p className="text-[10px] text-[#52525B]">
                Questions? Email support@redpep.shop with order #{orderId}
              </p>
              <button
                onClick={() => navigate('/shop')}
                className="text-sm text-[#A1A1AA] hover:text-white transition-colors"
              >
                Continue Shopping
              </button>
            </div>
          </motion.div>
        </div>
      </div>
    );
  }

  // Order complete screen — Stripe Payment Success
  if (orderComplete && paymentMethod === 'stripe') {
    return (
      <div className="min-h-screen py-12" data-testid="order-complete-stripe">
        <div className="max-w-xl mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-[#0A0A0A] border border-white/10 p-8 text-center"
          >
            <div className="w-16 h-16 bg-[#34C759]/20 rounded-full flex items-center justify-center mx-auto mb-5">
              <CheckCircle2 className="w-8 h-8 text-[#34C759]" />
            </div>
            
            <h1 className="text-2xl font-bold text-white mb-1">Payment Successful!</h1>
            <p className="text-[#A1A1AA] mb-6">
              Order <span className="text-white font-semibold">#{orderId}</span> has been confirmed.
            </p>

            <div className="bg-[#1C1C1E] border border-white/10 p-4 mb-6">
              <div className="flex justify-between text-sm">
                <span className="text-[#A1A1AA]">Total Paid</span>
                <span className="text-[#34C759] font-semibold">${orderTotal.toFixed(2)}</span>
              </div>
            </div>

            <p className="text-sm text-[#A1A1AA] mb-6">
              You will receive a confirmation email shortly.
            </p>

            <Button
              onClick={() => navigate('/shop')}
              className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none w-full h-12"
              data-testid="checkout-continue-btn"
            >
              Continue Shopping
            </Button>

            <p className="text-[10px] text-[#52525B] mt-4">
              Questions? Email support@redpep.shop with order #{orderId}
            </p>
          </motion.div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen py-12" data-testid="checkout-page">
      <div className="max-w-6xl mx-auto px-4 md:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <button
            onClick={() => navigate('/cart')}
            className="flex items-center gap-2 text-[#A1A1AA] hover:text-white mb-4 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Cart
          </button>
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Checkout
          </p>
          <h1 className="text-4xl font-bold text-white">SHIPPING INFORMATION</h1>
        </motion.div>

        <form onSubmit={handleSubmit}>
          <div className="grid lg:grid-cols-3 gap-8">
            {/* Form */}
            <div className="lg:col-span-2 space-y-6">
              {/* Contact */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-[#0A0A0A] border border-white/10 p-6"
              >
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <CreditCard className="w-5 h-5 text-[#FF3B30]" />
                  Contact Information
                </h2>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm text-[#A1A1AA] mb-2">Email *</label>
                    <Input
                      type="email"
                      value={formData.email}
                      onChange={(e) => handleChange('email', e.target.value)}
                      onBlur={saveAbandonedCart}
                      className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.email ? 'border-[#FF3B30]' : ''}`}
                      placeholder="your@email.com"
                      data-testid="checkout-email"
                    />
                    {errors.email && <p className="text-[#FF3B30] text-xs mt-1">{errors.email}</p>}
                  </div>
                  
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm text-[#A1A1AA] mb-2">First Name *</label>
                      <Input
                        value={formData.firstName}
                        onChange={(e) => handleChange('firstName', e.target.value)}
                        className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.firstName ? 'border-[#FF3B30]' : ''}`}
                        data-testid="checkout-firstname"
                      />
                      {errors.firstName && <p className="text-[#FF3B30] text-xs mt-1">{errors.firstName}</p>}
                    </div>
                    <div>
                      <label className="block text-sm text-[#A1A1AA] mb-2">Last Name *</label>
                      <Input
                        value={formData.lastName}
                        onChange={(e) => handleChange('lastName', e.target.value)}
                        className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.lastName ? 'border-[#FF3B30]' : ''}`}
                        data-testid="checkout-lastname"
                      />
                      {errors.lastName && <p className="text-[#FF3B30] text-xs mt-1">{errors.lastName}</p>}
                    </div>
                  </div>
                  
                  <div>
                    <label className="block text-sm text-[#A1A1AA] mb-2">Phone *</label>
                    <Input
                      type="tel"
                      value={formData.phone}
                      onChange={(e) => handleChange('phone', e.target.value)}
                      className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.phone ? 'border-[#FF3B30]' : ''}`}
                      placeholder="(555) 555-5555"
                      data-testid="checkout-phone"
                    />
                    {errors.phone && <p className="text-[#FF3B30] text-xs mt-1">{errors.phone}</p>}
                  </div>
                </div>
              </motion.div>

              {/* Shipping */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
                className="bg-[#0A0A0A] border border-white/10 p-6"
              >
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <Truck className="w-5 h-5 text-[#FF3B30]" />
                  Shipping Address
                </h2>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm text-[#A1A1AA] mb-2">Street Address *</label>
                    <Input
                      value={formData.address}
                      onChange={(e) => handleChange('address', e.target.value)}
                      className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.address ? 'border-[#FF3B30]' : ''}`}
                      placeholder="123 Main St"
                      data-testid="checkout-address"
                    />
                    {errors.address && <p className="text-[#FF3B30] text-xs mt-1">{errors.address}</p>}
                  </div>
                  
                  <div>
                    <label className="block text-sm text-[#A1A1AA] mb-2">Apartment, suite, etc. (optional)</label>
                    <Input
                      value={formData.apartment}
                      onChange={(e) => handleChange('apartment', e.target.value)}
                      className="bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white"
                      placeholder="Apt 4B"
                    />
                  </div>
                  
                  <div className="grid md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm text-[#A1A1AA] mb-2">City *</label>
                      <Input
                        value={formData.city}
                        onChange={(e) => handleChange('city', e.target.value)}
                        className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.city ? 'border-[#FF3B30]' : ''}`}
                        data-testid="checkout-city"
                      />
                      {errors.city && <p className="text-[#FF3B30] text-xs mt-1">{errors.city}</p>}
                    </div>
                    <div>
                      <label className="block text-sm text-[#A1A1AA] mb-2">State *</label>
                      <Select value={formData.state} onValueChange={(value) => handleChange('state', value)}>
                        <SelectTrigger className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none ${errors.state ? 'border-[#FF3B30]' : ''}`}>
                          <SelectValue placeholder="Select" />
                        </SelectTrigger>
                        <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none max-h-60">
                          {US_STATES.map(state => (
                            <SelectItem key={state} value={state} className="hover:bg-[#FF3B30]/10">
                              {state}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                      {errors.state && <p className="text-[#FF3B30] text-xs mt-1">{errors.state}</p>}
                    </div>
                    <div>
                      <label className="block text-sm text-[#A1A1AA] mb-2">ZIP Code *</label>
                      <Input
                        value={formData.zipCode}
                        onChange={(e) => handleChange('zipCode', e.target.value)}
                        className={`bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white ${errors.zipCode ? 'border-[#FF3B30]' : ''}`}
                        placeholder="12345"
                        data-testid="checkout-zip"
                      />
                      {errors.zipCode && <p className="text-[#FF3B30] text-xs mt-1">{errors.zipCode}</p>}
                    </div>
                  </div>
                </div>
              </motion.div>

              {/* Confirmations */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="bg-[#0A0A0A] border border-white/10 p-6"
              >
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-[#FF3B30]" />
                  Required Confirmations
                </h2>
                
                <div className="space-y-4">
                  <div className={`flex items-start gap-3 p-4 ${errors.researchConfirm ? 'bg-[#FF3B30]/10 border border-[#FF3B30]/30' : 'bg-[#1C1C1E]'}`}>
                    <Checkbox
                      id="research"
                      checked={formData.researchConfirm}
                      onCheckedChange={(checked) => handleChange('researchConfirm', checked)}
                      className="mt-0.5 border-white/20 data-[state=checked]:bg-[#FF3B30] data-[state=checked]:border-[#FF3B30] rounded-none"
                      data-testid="research-checkbox"
                    />
                    <label htmlFor="research" className="text-sm text-[#A1A1AA] cursor-pointer">
                      I confirm that I am a qualified researcher and these products are for 
                      <span className="text-white font-semibold"> in-vitro research use only</span>. 
                      Not for human or animal consumption.
                    </label>
                  </div>
                  
                  <div className={`flex items-start gap-3 p-4 ${errors.termsAgree ? 'bg-[#FF3B30]/10 border border-[#FF3B30]/30' : 'bg-[#1C1C1E]'}`}>
                    <Checkbox
                      id="terms"
                      checked={formData.termsAgree}
                      onCheckedChange={(checked) => handleChange('termsAgree', checked)}
                      className="mt-0.5 border-white/20 data-[state=checked]:bg-[#FF3B30] data-[state=checked]:border-[#FF3B30] rounded-none"
                      data-testid="terms-checkbox"
                    />
                    <label htmlFor="terms" className="text-sm text-[#A1A1AA] cursor-pointer">
                      I agree to the <a href="/terms" className="text-[#FF3B30] hover:underline">Terms & Conditions</a> and 
                      confirm I am 21 years or older.
                    </label>
                  </div>
                </div>
              </motion.div>

              {/* Payment Method */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                className="bg-[#0A0A0A] border border-white/10 p-6"
              >
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <Wallet className="w-5 h-5 text-[#FF3B30]" />
                  Payment Method
                </h2>
                
                <div className="space-y-3">
                  <button
                    type="button"
                    onClick={() => setPaymentMethod('stripe')}
                    className={`w-full flex items-center gap-4 p-4 border transition-colors ${
                      paymentMethod === 'stripe'
                        ? 'border-[#FF3B30] bg-[#FF3B30]/5'
                        : 'border-white/10 bg-[#1C1C1E] hover:border-white/20'
                    }`}
                    data-testid="payment-method-stripe"
                  >
                    <CreditCard className={`w-5 h-5 ${paymentMethod === 'stripe' ? 'text-[#FF3B30]' : 'text-[#A1A1AA]'}`} />
                    <div className="text-left flex-1">
                      <p className={`text-sm font-semibold ${paymentMethod === 'stripe' ? 'text-white' : 'text-[#A1A1AA]'}`}>
                        Credit / Debit Card
                      </p>
                      <p className="text-xs text-[#52525B]">Visa, Mastercard, Amex, Klarna, Affirm</p>
                    </div>
                    <div className={`w-4 h-4 rounded-full border-2 flex items-center justify-center ${
                      paymentMethod === 'stripe' ? 'border-[#FF3B30]' : 'border-white/20'
                    }`}>
                      {paymentMethod === 'stripe' && <div className="w-2 h-2 rounded-full bg-[#FF3B30]" />}
                    </div>
                  </button>

                  <button
                    type="button"
                    onClick={() => setPaymentMethod('btc')}
                    className={`w-full flex items-center gap-4 p-4 border transition-colors ${
                      paymentMethod === 'btc'
                        ? 'border-[#FF9500] bg-[#FF9500]/5'
                        : 'border-white/10 bg-[#1C1C1E] hover:border-white/20'
                    }`}
                    data-testid="payment-method-btc"
                  >
                    <Bitcoin className={`w-5 h-5 ${paymentMethod === 'btc' ? 'text-[#FF9500]' : 'text-[#A1A1AA]'}`} />
                    <div className="text-left flex-1">
                      <p className={`text-sm font-semibold ${paymentMethod === 'btc' ? 'text-white' : 'text-[#A1A1AA]'}`}>
                        Bitcoin (BTC)
                      </p>
                      <p className="text-xs text-[#52525B]">Pay with cryptocurrency</p>
                    </div>
                    <div className={`w-4 h-4 rounded-full border-2 flex items-center justify-center ${
                      paymentMethod === 'btc' ? 'border-[#FF9500]' : 'border-white/20'
                    }`}>
                      {paymentMethod === 'btc' && <div className="w-2 h-2 rounded-full bg-[#FF9500]" />}
                    </div>
                  </button>
                </div>
              </motion.div>

              {errors.submit && (
                <div className="p-4 bg-[#FF3B30]/10 border border-[#FF3B30]/30 text-[#FF3B30] text-sm">
                  {errors.submit}
                </div>
              )}
            </div>

            {/* Order Summary */}
            <div className="lg:col-span-1">
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="bg-[#0A0A0A] border border-white/10 p-6 sticky top-24"
              >
                <h2 className="text-xl font-bold text-white mb-6">Order Summary</h2>
                
                {/* Items */}
                <div className="space-y-4 mb-6 max-h-60 overflow-y-auto">
                  {items.map(item => (
                    <div key={`${item.id}-${item.isBulk}-${item.bulkQty}`} className="flex gap-3">
                      <div className="w-16 h-16 bg-[#1C1C1E] flex-shrink-0 overflow-hidden">
                        <ProductImage
                          productId={item.id}
                          product={item}
                          alt={item.name}
                        />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-white text-sm font-semibold truncate">{item.name}</p>
                        <p className="text-xs text-[#A1A1AA]">{item.dosage} × {item.quantity}</p>
                        <p className="text-[#FF3B30] font-semibold">${(item.price * item.quantity).toFixed(2)}</p>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Totals */}
                <div className="space-y-3 border-t border-white/10 pt-4 mb-4">
                  {/* Promo code */}
                  <div className="flex gap-2">
                    <Input
                      placeholder="Promo code"
                      value={promoCode}
                      onChange={e => { setPromoCode(e.target.value); setPromoError(''); }}
                      className="flex-1 bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white text-sm uppercase"
                      data-testid="promo-code-input"
                    />
                    <Button
                      type="button"
                      onClick={applyPromoCode}
                      disabled={promoLoading || !promoCode.trim()}
                      variant="outline"
                      className="border-white/10 text-[#A1A1AA] rounded-none h-9 text-sm"
                      data-testid="apply-promo-btn"
                    >
                      {promoLoading ? '...' : 'Apply'}
                    </Button>
                  </div>
                  {promoError && <p className="text-[#FF3B30] text-xs">{promoError}</p>}
                  {promoResult && (
                    <div className="flex justify-between text-sm bg-[#34C759]/10 border border-[#34C759]/20 px-3 py-2">
                      <span className="text-[#34C759]">{promoResult.label} ({promoResult.code})</span>
                      <span className="text-[#34C759]">-${promoResult.discount.toFixed(2)}</span>
                    </div>
                  )}

                  {/* Loyalty Points Redemption */}
                  {token && loyaltyPoints > 0 && loyaltySettings?.enabled && (
                    <div className="bg-[#FF9500]/5 border border-[#FF9500]/20 p-3" data-testid="loyalty-redeem-section">
                      <p className="text-xs text-[#FF9500] font-semibold mb-2">
                        You have {loyaltyPoints.toLocaleString()} loyalty points
                      </p>
                      {loyaltyDiscount > 0 ? (
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-[#34C759]">
                            Points discount ({loyaltyRedeem} pts)
                          </span>
                          <div className="flex items-center gap-2">
                            <span className="text-sm text-[#34C759]">-${loyaltyDiscount.toFixed(2)}</span>
                            <button
                              type="button"
                              onClick={removeLoyaltyDiscount}
                              className="text-xs text-[#FF3B30] hover:underline"
                              data-testid="remove-loyalty-btn"
                            >
                              Remove
                            </button>
                          </div>
                        </div>
                      ) : (
                        <div className="flex gap-2">
                          <Input
                            type="number"
                            placeholder={`Min ${loyaltySettings.minRedemption}`}
                            value={loyaltyRedeem || ''}
                            onChange={e => { setLoyaltyRedeem(Math.min(parseInt(e.target.value) || 0, loyaltyPoints)); setLoyaltyError(''); }}
                            className="flex-1 bg-[#1C1C1E] border-white/10 h-8 rounded-none text-white text-xs"
                            data-testid="loyalty-points-input"
                          />
                          <Button
                            type="button"
                            onClick={applyLoyaltyPoints}
                            disabled={loyaltyRedeem < (loyaltySettings.minRedemption || 100)}
                            variant="outline"
                            className="border-[#FF9500]/30 text-[#FF9500] rounded-none h-8 text-xs"
                            data-testid="apply-loyalty-btn"
                          >
                            Redeem
                          </Button>
                        </div>
                      )}
                      {loyaltyError && <p className="text-[#FF3B30] text-xs mt-1">{loyaltyError}</p>}
                    </div>
                  )}

                  <div className="flex justify-between text-sm">
                    <span className="text-[#A1A1AA]">Subtotal</span>
                    <span className="text-white">${getSubtotal().toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between text-sm items-center">
                    <span className="text-[#A1A1AA] flex items-center gap-1.5">
                      Shipping
                      <TooltipProvider delayDuration={200}>
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <Info className="w-3 h-3 text-[#52525B] hover:text-[#A1A1AA] cursor-help transition-colors" data-testid="checkout-shipping-tooltip-trigger" />
                          </TooltipTrigger>
                          <TooltipContent side="top" className="bg-[#1C1C1E] border border-white/10 text-white p-3 max-w-[220px]" data-testid="checkout-shipping-tooltip">
                            <p className="text-[11px] font-semibold mb-1.5 text-[#FF3B30]">Shipping Timeline</p>
                            <div className="space-y-1 text-[10px] text-[#A1A1AA]">
                              <p>Processing: <span className="text-white font-medium">1-2 business days</span></p>
                              <p>Delivery: <span className="text-white font-medium">3-5 business days</span></p>
                              <div className="border-t border-white/10 mt-1.5 pt-1.5">
                                <p className="text-[#FFD700] font-medium">Total: 4-7 business days</p>
                              </div>
                            </div>
                          </TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    </span>
                    {getShipping() === 0 ? (
                      <span className="text-[#34C759] font-semibold">FREE</span>
                    ) : (
                      <span className="text-white">${getShipping().toFixed(2)}</span>
                    )}
                  </div>
                  {getSubtotal() < FREE_SHIPPING_THRESHOLD && (
                    <p className="text-xs text-[#FF9500] mt-1" data-testid="free-shipping-hint">
                      Add ${(FREE_SHIPPING_THRESHOLD - getSubtotal()).toFixed(0)} more for free shipping!
                    </p>
                  )}
                  <p className="text-[10px] text-[#52525B]" data-testid="checkout-processing-notice">
                    Please allow up to 2 days for processing.
                  </p>
                  {promoResult && (
                    <div className="flex justify-between text-sm">
                      <span className="text-[#34C759]">Promo Discount</span>
                      <span className="text-[#34C759]">-${promoResult.discount.toFixed(2)}</span>
                    </div>
                  )}
                  {loyaltyDiscount > 0 && (
                    <div className="flex justify-between text-sm">
                      <span className="text-[#FF9500]">Loyalty Discount</span>
                      <span className="text-[#FF9500]">-${loyaltyDiscount.toFixed(2)}</span>
                    </div>
                  )}
                  <div className="flex justify-between text-lg font-bold pt-3 border-t border-white/10">
                    <span className="text-white">Total</span>
                    <span className="text-[#FF3B30]">${getFinalTotal().toFixed(2)}</span>
                  </div>
                </div>

                <Button
                  type="submit"
                  disabled={isSubmitting}
                  className="w-full bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-14 font-bold text-base btn-glow"
                  data-testid="place-order-btn"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                      PROCESSING...
                    </>
                  ) : (
                    paymentMethod === 'stripe' ? 'PLACE ORDER — PAY WITH CARD' : 'PLACE ORDER — PAY WITH BITCOIN'
                  )}
                </Button>
                
                <p className="text-xs text-[#52525B] text-center mt-4">
                  {paymentMethod === 'stripe' ? 'Secure payment via Stripe' : 'Payment via Bitcoin (BTC)'}
                </p>
              </motion.div>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CheckoutPage;
