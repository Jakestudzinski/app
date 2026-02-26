import { useState, useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";

// Context
import { CartProvider } from "./context/CartContext";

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

function App() {
  const [isVerified, setIsVerified] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check if user has already verified their age
    const verified = localStorage.getItem('redpep_age_verified');
    if (verified === 'true') {
      setIsVerified(true);
    }
    setIsLoading(false);
  }, []);

  const handleVerified = () => {
    setIsVerified(true);
  };

  // Show loading state briefly
  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#050505] flex items-center justify-center">
        <div className="loading-spinner" />
      </div>
    );
  }

  // Show age verification modal if not verified
  if (!isVerified) {
    return (
      <div className="min-h-screen bg-[#050505]">
        <AgeVerificationModal onVerified={handleVerified} />
      </div>
    );
  }

  return (
    <CartProvider>
      <div className="App min-h-screen bg-[#050505] noise-overlay">
        <BrowserRouter>
          <Header />
          <CartSlideout />
          <main>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/shop" element={<ShopPage />} />
              <Route path="/coa" element={<COAPage />} />
              <Route path="/about" element={<AboutPage />} />
              <Route path="/contact" element={<ContactPage />} />
              <Route path="/terms" element={<TermsPage />} />
              <Route path="/cart" element={<CartPage />} />
              <Route path="/checkout" element={<CheckoutPage />} />
            </Routes>
          </main>
          <Footer />
        </BrowserRouter>
      </div>
    </CartProvider>
  );
}

export default App;
