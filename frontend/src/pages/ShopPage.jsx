import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Search, Filter, Truck } from 'lucide-react';
import { SEOHead, BreadcrumbSchema, ProductListSchema } from '../components/SEOHead';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { ProductCard } from '../components/ProductCard';
import { ProductDetailModal } from '../components/ProductDetailModal';
import { getAllProducts } from '../data/products';
import { useRecentlyViewed } from '../hooks/useRecentlyViewed';
import ProductImage from '../components/ProductImage';
import PriceMatchBanner from '../components/PriceMatchBanner';
import { LaunchBanner } from '../components/LaunchBanner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const staticProducts = getAllProducts();

export const ShopPage = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [purchaseFilter, setPurchaseFilter] = useState('all');
  const [sortBy, setSortBy] = useState('name');
  const [viewMode, setViewMode] = useState('grid');
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [stockStatus, setStockStatus] = useState({});
  const [pricingOverrides, setPricingOverrides] = useState({});
  const [customProducts, setCustomProducts] = useState([]);
  const [customerTier, setCustomerTier] = useState(null);
  const [customerToken, setCustomerToken] = useState(null);
  const [priceMatches, setPriceMatches] = useState({});
  const [totalMatches, setTotalMatches] = useState(0);
  const [productRatings, setProductRatings] = useState({});
  const [custBanner, setCustBanner] = useState(null);
  const { viewedIds, addViewed } = useRecentlyViewed();

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/stock`)
      .then(r => r.json())
      .then(d => setStockStatus(d || {}))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/pricing`)
      .then(r => r.json())
      .then(d => setPricingOverrides(d || {}))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/products/custom`)
      .then(r => r.json())
      .then(d => setCustomProducts(d.products || []))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/price-match/count`)
      .then(r => r.json())
      .then(d => setTotalMatches(d.count || 0))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/reviews/ratings`)
      .then(r => r.json())
      .then(d => setProductRatings(d.ratings || {}))
      .catch(() => {});
    fetch(`${BACKEND_URL}/api/customer-banner`)
      .then(r => r.json())
      .then(d => { if (d && d.enabled) setCustBanner(d); })
      .catch(() => {});

    // Check if customer is logged in and get their tier
    const token = localStorage.getItem('redpep_customer_token');
    if (token) {
      setCustomerToken(token);
      fetch(`${BACKEND_URL}/api/auth/loyalty`, {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then(r => r.ok ? r.json() : null)
        .then(d => { if (d) setCustomerTier(d.tier); })
        .catch(() => {});
      // Fetch active price matches
      fetch(`${BACKEND_URL}/api/price-match/active`, {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then(r => r.ok ? r.json() : null)
        .then(d => { if (d) setPriceMatches(d.matches || {}); })
        .catch(() => {});
    }
  }, []);

  const allProducts = [...staticProducts, ...customProducts.map(cp => ({
    ...cp,
    purchaseType: cp.purchaseType || 'individual',
    singlePrice: cp.singlePrice,
    bulkPrice: cp.bulkPrice,
    bulkQty: cp.bulkQty || 10,
    isCustom: true,
  }))];

  const categories = ['All', ...new Set(allProducts.map(p => p.category).filter(Boolean))];

  const isOutOfStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object') {
      // If per-variant data exists, both must be out for full OOS
      if (s.individualInStock !== undefined || s.bulkInStock !== undefined) {
        return !s.individualInStock && !s.bulkInStock;
      }
      return s.inStock === false;
    }
    return s === false;
  };

  const isLowStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object') return s.lowStock === true;
    return false;
  };

  const getVariantStock = (id) => {
    const s = stockStatus[id];
    if (typeof s === 'object' && (s.individualInStock !== undefined || s.bulkInStock !== undefined)) {
      return { individualInStock: s.individualInStock !== false, bulkInStock: s.bulkInStock !== false };
    }
    return null;
  };

  // Get recently viewed product objects (exclude currently selected)
  const recentlyViewedProducts = viewedIds
    .map(id => allProducts.find(p => p.id === id))
    .filter(Boolean)
    .filter(p => p.id !== selectedProduct?.id);

  // Get related products (same category, excluding current)
  const getRelatedProducts = (product) => {
    if (!product) return [];
    return allProducts
      .filter(p => p.id !== product.id && p.category === product.category)
      .slice(0, 4);
  };

  const filteredProducts = allProducts
    .filter(product => {
      const matchesSearch = product.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                           product.description.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory = selectedCategory === 'All' || product.category === selectedCategory;
      const matchesPurchaseType = purchaseFilter === 'all' || 
        (purchaseFilter === 'individual' && product.purchaseType === 'individual') ||
        (purchaseFilter === 'bulk' && product.purchaseType === 'bulk-only');
      return matchesSearch && matchesCategory && matchesPurchaseType;
    })
    .sort((a, b) => {
      // Push out of stock items to the end
      const aOOS = isOutOfStock(a.id);
      const bOOS = isOutOfStock(b.id);
      if (aOOS !== bOOS) return aOOS ? 1 : -1;

      // When showing "both", individual first then bulk
      if (purchaseFilter === 'all') {
        const aInd = a.purchaseType === 'individual' || !a.purchaseType;
        const bInd = b.purchaseType === 'individual' || !b.purchaseType;
        if (aInd !== bInd) return aInd ? -1 : 1;
      }
      
      if (sortBy === 'name') return a.name.localeCompare(b.name);
      if (sortBy === 'price-low') {
        const priceA = a.singlePrice || a.bulkPrice / 10;
        const priceB = b.singlePrice || b.bulkPrice / 10;
        return priceA - priceB;
      }
      if (sortBy === 'price-high') {
        const priceA = a.singlePrice || a.bulkPrice / 10;
        const priceB = b.singlePrice || b.bulkPrice / 10;
        return priceB - priceA;
      }
      return 0;
    });

  const handleViewDetails = (product) => {
    setSelectedProduct(product);
    setIsModalOpen(true);
    addViewed(product.id);
  };

  const handleViewRelated = (product) => {
    setSelectedProduct(product);
    addViewed(product.id);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedProduct(null);
  };

  const handlePriceMatched = (productId, matchedPrice, matchId) => {
    setPriceMatches(prev => ({ ...prev, [productId]: { matchedPrice, matchId } }));
  };

  return (
    <div className="min-h-screen" data-testid="shop-page">
      <SEOHead path="/shop" />
      <BreadcrumbSchema items={[{ name: 'Home', path: '/' }, { name: 'Shop', path: '/shop' }]} />
      <ProductListSchema products={filteredProducts} />
      <LaunchBanner />
      {custBanner && custBanner.enabled && custBanner.message && (
        <div
          className={`border-b text-center py-3 px-4 text-sm font-medium ${
            custBanner.type === 'warning' ? 'bg-[#FF9500]/10 border-[#FF9500]/20 text-[#FF9500]' :
            custBanner.type === 'success' ? 'bg-[#34C759]/10 border-[#34C759]/20 text-[#34C759]' :
            custBanner.type === 'promo' ? 'bg-[#FFD700]/10 border-[#FFD700]/20 text-[#FFD700]' :
            'bg-[#007AFF]/10 border-[#007AFF]/20 text-[#007AFF]'
          }`}
          data-testid="customer-broadcast-banner"
        >
          {custBanner.message}
        </div>
      )}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-12">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-8">
            <div>
              <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
                Product Catalog
              </p>
              <h1 className="text-4xl md:text-5xl font-bold text-white mb-4">
                <span className="flame-wrap">
                  <span className="fiery-text">RESEARCH</span>
                  <span className="flame-particles" aria-hidden="true">
                    <span className="flame-particle" /><span className="flame-particle" /><span className="flame-particle" />
                    <span className="flame-particle" /><span className="flame-particle" /><span className="flame-particle" />
                    <span className="flame-particle" /><span className="flame-particle" /><span className="flame-particle" />
                    <span className="flame-particle" /><span className="flame-particle" /><span className="flame-particle" />
                    <span className="flame-particle" /><span className="flame-particle" /><span className="flame-particle" />
                  </span>
                </span> PEPTIDES
              </h1>
              <p className="text-[#A1A1AA] max-w-2xl">
                Browse our selection of ultra-pure research compounds. All products are intended 
                strictly for in-vitro laboratory research only.
              </p>
              <div className="mt-4 inline-flex items-center gap-2 bg-[#34C759]/10 border border-[#34C759]/30 px-4 py-2" data-testid="free-shipping-banner">
                <Truck className="w-4 h-4 text-[#34C759]" />
                <span className="text-sm font-bold text-[#34C759]">FREE SHIPPING on orders over $200</span>
              </div>
            </div>

            {/* Payment Methods */}
            <div className="lg:mt-8 flex-shrink-0" data-testid="payment-methods">
              <p className="text-[10px] text-[#52525B] uppercase tracking-widest mb-2">We Accept</p>
              <div className="flex flex-wrap gap-2 max-w-[220px]">
                {['Visa', 'Mastercard', 'Amex', 'Discover', 'Apple Pay', 'Google Pay', 'WooPay', 'Klarna', 'Affirm', 'Afterpay'].map(method => (
                  <span key={method} className="bg-[#1C1C1E] border border-white/10 px-2 py-1 text-[9px] font-medium text-[#A1A1AA] whitespace-nowrap">
                    {method}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </motion.div>

        {/* Price Match Banner */}
        <PriceMatchBanner variant="shop" />

        {/* Filters bar */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-[#0A0A0A] border border-white/10 p-4 md:p-6 mb-8"
        >
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search */}
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-[#52525B]" />
              <Input
                type="text"
                placeholder="Search peptides..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 bg-[#1C1C1E] border-white/10 h-12 rounded-none text-white placeholder:text-[#52525B]"
                data-testid="search-input"
              />
            </div>

            {/* Category filter */}
            <Select value={selectedCategory} onValueChange={setSelectedCategory}>
              <SelectTrigger 
                className="w-full lg:w-44 bg-[#1C1C1E] border-white/10 h-12 rounded-none"
                data-testid="category-filter"
              >
                <SelectValue placeholder="Category" />
              </SelectTrigger>
              <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                {categories.map(cat => (
                  <SelectItem key={cat} value={cat} className="hover:bg-[#FF3B30]/10">
                    {cat}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            {/* Sort */}
            <Select value={sortBy} onValueChange={setSortBy}>
              <SelectTrigger 
                className="w-full lg:w-44 bg-[#1C1C1E] border-white/10 h-12 rounded-none"
                data-testid="sort-filter"
              >
                <SelectValue placeholder="Sort by" />
              </SelectTrigger>
              <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                <SelectItem value="name" className="hover:bg-[#FF3B30]/10">Name A-Z</SelectItem>
                <SelectItem value="price-low" className="hover:bg-[#FF3B30]/10">Price: Low to High</SelectItem>
                <SelectItem value="price-high" className="hover:bg-[#FF3B30]/10">Price: High to Low</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Purchase type inline buttons */}
          <div className="flex items-center gap-2 mt-4" data-testid="purchase-filter">
            {[
              { value: 'all', label: 'Both' },
              { value: 'individual', label: 'Individual' },
              { value: 'bulk', label: 'Bulk' },
            ].map(opt => (
              <button
                key={opt.value}
                onClick={() => setPurchaseFilter(opt.value)}
                className={`px-4 py-2 text-xs font-bold uppercase tracking-wider border transition-all ${
                  purchaseFilter === opt.value
                    ? 'bg-[#FF3B30] border-[#FF3B30] text-white'
                    : 'bg-transparent border-white/10 text-[#52525B] hover:text-white hover:border-white/30'
                }`}
                data-testid={`filter-${opt.value}`}
              >
                {opt.label}
              </button>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-[#FF6B00]" data-testid="shipping-info">
            Some items available in bulk only. All items ship from US. Bulk items ship from AZ. Single items ship from FL.
          </p>
        </motion.div>

        {/* Results count */}
        <div className="flex justify-between items-center mb-6">
          <p className="text-sm text-[#A1A1AA]">
            Showing <span className="text-white font-semibold">{filteredProducts.length}</span> products
          </p>
        </div>

        {/* Products grid */}
        {filteredProducts.length > 0 ? (
          <div className="grid gap-6 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {filteredProducts.map((product, index) => (
              <ProductCard 
                key={product.id} 
                product={product} 
                index={index} 
                onViewDetails={handleViewDetails}
                outOfStock={isOutOfStock(product.id)}
                lowStock={isLowStock(product.id)}
                priceOverride={pricingOverrides[product.id]}
                stockInfo={stockStatus[product.id]}
                rating={productRatings[product.id]}
                variantStock={getVariantStock(product.id)}
              />
            ))}
          </div>
        ) : (
          <div className="text-center py-20">
            <p className="text-[#A1A1AA]">No products found matching your criteria.</p>
          </div>
        )}

        {/* Product Detail Modal */}
        <ProductDetailModal 
          product={selectedProduct}
          isOpen={isModalOpen}
          onClose={handleCloseModal}
          relatedProducts={getRelatedProducts(selectedProduct)}
          onViewRelated={handleViewRelated}
          outOfStock={selectedProduct ? isOutOfStock(selectedProduct.id) : false}
          priceOverride={selectedProduct ? pricingOverrides[selectedProduct.id] : null}
          stockInfo={selectedProduct ? stockStatus[selectedProduct.id] : null}
          customerTier={customerTier}
          customerToken={customerToken}
          onPriceMatched={handlePriceMatched}
          totalMatches={totalMatches}
          activePriceMatch={selectedProduct ? priceMatches[selectedProduct.id] : null}
          variantStock={selectedProduct ? getVariantStock(selectedProduct.id) : null}
        />

        {/* Recently Viewed */}
        {recentlyViewedProducts.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mt-16"
            data-testid="recently-viewed-section"
          >
            <h2 className="text-lg font-bold text-white uppercase tracking-wide mb-6">
              Recently Viewed
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
              {recentlyViewedProducts.slice(0, 6).map(product => (
                <button
                  key={product.id}
                  onClick={() => handleViewDetails(product)}
                  className="bg-[#0A0A0A] border border-white/5 hover:border-[#FF3B30]/30 p-3 transition-all text-left group"
                  data-testid={`recently-viewed-${product.id}`}
                >
                  <div className="aspect-square mb-2 overflow-hidden">
                    <ProductImage productId={product.id} product={product} alt={product.name} />
                  </div>
                  <p className="text-xs font-semibold text-white truncate group-hover:text-[#FF3B30] transition-colors">
                    {product.name}
                  </p>
                  <p className="text-[10px] text-[#52525B]">{product.dosage}</p>
                  <p className="text-xs text-[#FF3B30] font-bold mt-1">
                    ${product.singlePrice || (product.bulkPrice / 10).toFixed(0)}/ea
                  </p>
                </button>
              ))}
            </div>
          </motion.div>
        )}

        {/* Research disclaimer */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="mt-16 p-6 bg-[#0A0A0A] border border-white/10"
        >
          <p className="text-sm text-[#A1A1AA] text-center">
            <span className="text-[#FF3B30] font-semibold">RESEARCH USE ONLY</span> — All products 
            sold by Red Pepper Labs are intended strictly for in-vitro research and laboratory use only. 
            They are not intended for human or animal consumption, therapeutic use, or any clinical application.
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default ShopPage;
