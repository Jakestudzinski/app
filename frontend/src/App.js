import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, useLocation, Outlet } from "react-router-dom";

// Context
import { CartProvider } from "./context/CartContext";
import { AdminAuthProvider, useAdminAuth } from "./context/AdminAuthContext";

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
import { CartPage } from "./pages/CartPage";
import { CheckoutPage } from "./pages/CheckoutPage";
import { OrderTrackingPage } from "./pages/OrderTrackingPage";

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

function AdminGuard() {
  const { isAuthenticated, loading } = useAdminAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center">
        <div className="loading-spinner" />
      </div>
    );
  }

  if (!isAuthenticated) return <AdminLoginPage />;

  return <Outlet />;
}

function PublicWrapper() {
  const [isVerified, setIsVerified] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const verified = localStorage.getItem('redpep_age_verified');
    if (verified === 'true') setIsVerified(true);
    setIsLoading(false);
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center">
        <div className="loading-spinner" />
      </div>
    );
  }

  if (!isVerified) {
    return (
      <div className="min-h-screen bg-[#050505]">
        <AgeVerificationModal onVerified={() => setIsVerified(true)} />
      </div>
    );
  }

  return (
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
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Admin routes */}
        <Route path="/admin" element={<AdminAuthProvider><AdminGuard /></AdminAuthProvider>}>
          <Route element={<AdminLayout />}>
            <Route index element={<AdminDashboard />} />
            <Route path="orders" element={<AdminOrdersPage />} />
            <Route path="abandoned-carts" element={<AdminAbandonedCartsPage />} />
            <Route path="subscribers" element={<AdminSubscribersPage />} />
            <Route path="email-blast" element={<AdminEmailBlastPage />} />
            <Route path="promo-codes" element={<AdminPromoCodesPage />} />
            <Route path="messages" element={<AdminMessagesPage />} />
          </Route>
        </Route>

        {/* Public routes */}
        <Route element={<PublicWrapper />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/shop" element={<ShopPage />} />
          <Route path="/coa" element={<COAPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/terms" element={<TermsPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/track-order" element={<OrderTrackingPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
