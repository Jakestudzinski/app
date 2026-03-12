import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Outlet, Navigate, useParams, useLocation } from "react-router-dom";
import { OrganizationSchema, WebSiteSchema } from "./components/SEOHead";

// Scroll to top on route change
function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  return null;
}

// Context
import { CartProvider } from "./context/CartContext";
import { AdminAuthProvider, useAdminAuth } from "./context/AdminAuthContext";
import { CustomerAuthProvider } from "./context/CustomerAuthContext";

// Components
import { AgeVerificationModal } from "./components/AgeVerificationModal";
import { Header } from "./components/Header";
import { Footer } from "./components/Footer";
import { CartSlideout } from "./components/CartSlideout";

// Pages
import { HomePage } from "./pages/HomePage";
import { ShopPage } from "./pages/ShopPage";
import { COAPage } from "./pages/COAPage";
import { AboutPage } from "./pages/AboutPage";
import { ContactPage } from "./pages/ContactPage";
import { TermsPage } from "./pages/TermsPage";
import { PrivacyPage } from "./pages/PrivacyPage";
import { CartPage } from "./pages/CartPage";
import { CheckoutPage } from "./pages/CheckoutPage";
import { CheckoutSuccess } from "./pages/CheckoutSuccess";
import { OrderTrackingPage } from "./pages/OrderTrackingPage";
import { AuthPage } from "./pages/AuthPage";
import { AccountPage } from "./pages/AccountPage";
import { RewardsPage } from "./pages/RewardsPage";

// Admin
import AdminLayout from "./pages/admin/AdminLayout";
import AdminLoginPage from "./pages/admin/AdminLoginPage";
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminOrdersPage from "./pages/admin/AdminOrdersPage";
import AdminSubscribersPage from "./pages/admin/AdminSubscribersPage";
import AdminMessagesPage from "./pages/admin/AdminMessagesPage";
import AdminEmailBlastPage from "./pages/admin/AdminEmailBlastPage";
import AdminPromoCodesPage from "./pages/admin/AdminPromoCodesPage";
import AdminAbandonedCartsPage from "./pages/admin/AdminAbandonedCartsPage";
import AdminReferralsPage from "./pages/admin/AdminReferralsPage";
import AdminReviewsPage from "./pages/admin/AdminReviewsPage";
import AdminInventoryPage from "./pages/admin/AdminInventoryPage";
import AdminLoyaltyPage from "./pages/admin/AdminLoyaltyPage";
import AdminProductsPage from "./pages/admin/AdminProductsPage";
import AdminPriceMatchPage from "./pages/admin/AdminPriceMatchPage";
import AdminPartnersPage from "./pages/admin/AdminPartnersPage";
import AdminCustomerAnalyticsPage from "./pages/admin/AdminCustomerAnalyticsPage";
import AdminSEOPage from "./pages/admin/AdminSEOPage";
import AdminBansPage from "./pages/admin/AdminBansPage";

// Partner
import { PartnerAuthProvider } from "./context/PartnerAuthContext";
import PartnerPage from "./pages/PartnerPage";

function AdminGuard() {
  const { isAuthenticated, loading } = useAdminAuth();
  if (loading) return <div className="min-h-screen bg-[#050505] flex items-center justify-center"><div className="loading-spinner" /></div>;
  if (!isAuthenticated) return <AdminLoginPage />;
  return <Outlet />;
}

function PublicWrapper() {
  const [isVerified, setIsVerified] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Save referral code from URL
    const params = new URLSearchParams(window.location.search);
    const ref = params.get('ref');
    if (ref) localStorage.setItem('redpep_referral_code', ref);

    const verified = localStorage.getItem('redpep_age_verified');
    if (verified === 'true') setIsVerified(true);
    setIsLoading(false);

    // Track Google clicks
    const utmSource = params.get('utm_source');
    const referrer = document.referrer || '';
    if (utmSource === 'google' || referrer.includes('google.')) {
      fetch(`${process.env.REACT_APP_BACKEND_URL}/api/track-google-click`, { method: 'POST' }).catch(() => {});
    }
  }, []);

  // Track visit after verification (so DOB is available)
  useEffect(() => {
    if (!isVerified) return;
    const storedDob = localStorage.getItem('redpep_dob') || '';
    fetch(`${process.env.REACT_APP_BACKEND_URL}/api/track-visit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dob: storedDob }),
    }).catch(() => {});
  }, [isVerified]);

  if (isLoading) return <div className="min-h-screen bg-[#050505] flex items-center justify-center"><div className="loading-spinner" /></div>;

  if (!isVerified) {
    return (
      <div className="min-h-screen bg-[#050505]">
        <AgeVerificationModal onVerified={() => setIsVerified(true)} />
      </div>
    );
  }

  return (
    <CustomerAuthProvider>
      <CartProvider>
        <div className="App min-h-screen bg-[#050505] noise-overlay">
          <Header />
          <CartSlideout />
          <main>
            <Outlet />
          </main>
          <Footer />
        </div>
      </CartProvider>
    </CustomerAuthProvider>
  );
}

// Referral short link redirect
function ReferralRedirect() {
  const { code } = useParams();
  if (code) localStorage.setItem('redpep_referral_code', code);
  return <Navigate to={`/?ref=${code}`} replace />;
}

function App() {
  return (
    <BrowserRouter>
      <OrganizationSchema />
      <WebSiteSchema />
      <ScrollToTop />
      <Routes>
        {/* Referral short link */}
        <Route path="/r/:code" element={<ReferralRedirect />} />

        {/* Admin routes */}
        <Route path="/admin" element={<AdminAuthProvider><AdminGuard /></AdminAuthProvider>}>
          <Route element={<AdminLayout />}>
            <Route index element={<AdminDashboard />} />
            <Route path="orders" element={<AdminOrdersPage />} />
            <Route path="customers" element={<AdminCustomerAnalyticsPage />} />
            <Route path="abandoned-carts" element={<AdminAbandonedCartsPage />} />
            <Route path="subscribers" element={<AdminSubscribersPage />} />
            <Route path="email-blast" element={<AdminEmailBlastPage />} />
            <Route path="promo-codes" element={<AdminPromoCodesPage />} />
            <Route path="referrals" element={<AdminReferralsPage />} />
            <Route path="reviews" element={<AdminReviewsPage />} />
            <Route path="inventory" element={<AdminInventoryPage />} />
            <Route path="products" element={<AdminProductsPage />} />
            <Route path="price-match" element={<AdminPriceMatchPage />} />
            <Route path="loyalty" element={<AdminLoyaltyPage />} />
            <Route path="partners" element={<AdminPartnersPage />} />
            <Route path="messages" element={<AdminMessagesPage />} />
            <Route path="seo" element={<AdminSEOPage />} />
            <Route path="bans" element={<AdminBansPage />} />
          </Route>
        </Route>

        {/* Partner portal */}
        <Route path="/partners" element={<PartnerAuthProvider><PartnerPage /></PartnerAuthProvider>} />
        <Route path="/partner" element={<PartnerAuthProvider><PartnerPage /></PartnerAuthProvider>} />

        {/* Public routes */}
        <Route element={<PublicWrapper />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/shop" element={<ShopPage />} />
          <Route path="/coa" element={<COAPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/terms" element={<TermsPage />} />
          <Route path="/privacy" element={<PrivacyPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/checkout/success" element={<CheckoutSuccess />} />
          <Route path="/track-order" element={<OrderTrackingPage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/account" element={<AccountPage />} />
          <Route path="/rewards" element={<RewardsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
