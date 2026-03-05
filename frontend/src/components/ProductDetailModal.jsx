import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, FlaskConical, FileCheck, Beaker, ShoppingCart, AlertTriangle, ExternalLink, Check, BookOpen, Clock, Star } from 'lucide-react';
import { SEOHead, ProductSchema } from './SEOHead';
import { Button } from './ui/button';
import PriceMatchTool from './PriceMatchTool';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from './ui/select';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from './ui/dialog';
import { useCart } from '../context/CartContext';
import { getProductImage } from '../data/productImages';
import ProductImage from './ProductImage';

export const ProductDetailModal = ({ product, isOpen, onClose, relatedProducts = [], onViewRelated, outOfStock = false, priceOverride, stockInfo, customerTier, customerToken, onPriceMatched, totalMatches = 0, activePriceMatch, variantStock }) => {
  const [purchaseMode, setPurchaseMode] = useState('single');
  const [bulkQuantity, setBulkQuantity] = useState('10');
  const [addedToCart, setAddedToCart] = useState(false);
  const [localMatch, setLocalMatch] = useState(null);
  const [productReviews, setProductReviews] = useState([]);
  const [reviewAvg, setReviewAvg] = useState(0);
  const [reviewCount, setReviewCount] = useState(0);
  
  const { addToCart, setIsCartOpen } = useCart();
  const API = process.env.REACT_APP_BACKEND_URL;

  // Use either prop-provided match or locally matched price
  const activeMatch = localMatch || activePriceMatch;

  useEffect(() => {
    if (product?.id && isOpen) {
      fetch(`${API}/api/reviews/product/${product.id}`)
        .then(r => r.json())
        .then(d => {
          setProductReviews(d.reviews || []);
          setReviewAvg(d.averageRating || 0);
          setReviewCount(d.totalCount || 0);
        })
        .catch(() => {});
      // Auto-select available variant if one is OOS
      if (variantStock) {
        if (variantStock.individualInStock === false && variantStock.bulkInStock !== false) {
          setPurchaseMode('bulk');
        } else if (variantStock.bulkInStock === false && variantStock.individualInStock !== false) {
          setPurchaseMode('single');
        }
      }
    }
  }, [product?.id, isOpen, variantStock]);

  if (!product) return null;

  const isBulkOnly = product.purchaseType === 'bulk-only';
  const hasBulkPricing = product.bulkPrice !== null;
  const onSale = priceOverride?.onSale || false;
  const activeSingle = priceOverride?.singlePrice ?? product.singlePrice;
  const activeBulk = priceOverride?.bulkPrice ?? product.bulkPrice;
  const singleDown = priceOverride?.singlePrice != null && priceOverride.singlePrice < product.singlePrice;
  const bulkDown = priceOverride?.bulkPrice != null && priceOverride.bulkPrice < product.bulkPrice;
  const singlePct = singleDown ? Math.round((1 - activeSingle / product.singlePrice) * 100) : 0;
  const bulkPct = bulkDown ? Math.round((1 - activeBulk / product.bulkPrice) * 100) : 0;

  const getDisplayPrice = () => {
    if (isBulkOnly || purchaseMode === 'bulk') {
      return activeBulk * (parseInt(bulkQuantity) / 10);
    }
    return activeSingle;
  };

  const getOriginalPrice = () => {
    if (isBulkOnly || purchaseMode === 'bulk') {
      return product.bulkPrice * (parseInt(bulkQuantity) / 10);
    }
    return product.singlePrice;
  };

  const getQuantityDisplay = () => {
    if (isBulkOnly || purchaseMode === 'bulk') return `${bulkQuantity} units`;
    return '1 unit';
  };

  const handleAddToCart = () => {
    const isBulk = isBulkOnly || purchaseMode === 'bulk';
    const qty = isBulk ? parseInt(bulkQuantity) : 1;
    // Use price match if available, otherwise use sale/override price, then fallback to base price
    let finalPrice = null;
    if (activeMatch?.matchedPrice && ((isBulk && activeMatch.isBulk) || (!isBulk && !activeMatch.isBulk))) {
      finalPrice = activeMatch.matchedPrice;
    } else if (isBulk && activeBulk !== product.bulkPrice) {
      finalPrice = activeBulk * (qty / 10);
    } else if (!isBulk && activeSingle !== product.singlePrice) {
      finalPrice = activeSingle;
    }
    addToCart({ ...product, image: getProductImage(product.id).url }, 1, isBulk, qty, finalPrice);
    setAddedToCart(true);
    setTimeout(() => setAddedToCart(false), 2000);
  };

  const handleLocalPriceMatch = (productId, matchedPrice, matchId) => {
    setLocalMatch({ matchedPrice, matchId });
    if (onPriceMatched) onPriceMatched(productId, matchedPrice, matchId);
  };

  const handleViewCart = () => {
    onClose();
    setIsCartOpen(true);
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <SEOHead path="/shop" product={product} />
      <ProductSchema product={product} rating={reviewCount > 0 ? { avg: reviewAvg, count: reviewCount } : null} />
      <DialogContent className="bg-[#0A0A0A] border border-white/10 max-w-[590px] p-0 rounded-none overflow-hidden [&>button]:text-white [&>button]:opacity-100 [&>button]:top-3 [&>button]:right-3 [&>button]:z-20 [&>button]:bg-[#1C1C1E] [&>button]:rounded-full [&>button]:p-1.5 [&>button]:border [&>button]:border-white/20 [&>button]:hover:bg-[#FF3B30]" data-testid="product-detail-modal">
        {/* Top accent line */}
        <div className="h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500]" />
        
        <div className="p-5 md:p-6 overflow-y-auto max-h-[85vh]">
          {/* Header */}
          <DialogHeader className="mb-6">
            <div className="flex items-start justify-between">
              <div>
                {/* Badges */}
                <div className="flex items-center gap-2 mb-3">
                  <span className="bg-[#1C1C1E] border border-white/10 px-2 py-1 text-[10px] font-semibold text-[#34C759]">
                    99%+ PURE
                  </span>
                  {isBulkOnly && (
                    <span className="bg-[#FF6B00] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
                      BULK ONLY
                    </span>
                  )}
                </div>
                <DialogTitle className="text-2xl md:text-3xl font-bold text-white">
                  {product.name}
                </DialogTitle>
                <p className="text-[#A1A1AA] mt-1">{product.dosage}</p>
                {reviewCount > 0 && (
                  <div className="flex items-center gap-1.5 mt-2" data-testid="modal-product-rating">
                    <div className="flex gap-0.5">
                      {[1,2,3,4,5].map(i => (
                        <Star key={i} className={`w-3.5 h-3.5 ${i <= Math.round(reviewAvg) ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                      ))}
                    </div>
                    <span className="text-sm font-bold text-[#FF9500]">{reviewAvg}</span>
                    <span className="text-xs text-[#52525B]">({reviewCount})</span>
                  </div>
                )}
              </div>
            </div>
          </DialogHeader>

          {/* Product details grid */}
          <div className="grid md:grid-cols-2 gap-6 mb-6">
            {/* Image */}
            <div className="bg-[#050505] border border-white/5 aspect-square flex items-center justify-center relative overflow-hidden">
              <ProductImage 
                productId={product.id} 
                product={product}
                alt={product.name}
              />
              <div className="absolute bottom-3 left-3 right-3 bg-black/60 p-2">
                <p className="text-[10px] text-[#A1A1AA] text-center">
                  {product.category} • {product.form}
                </p>
              </div>
            </div>

            {/* Info */}
            <div>
              {/* Description */}
              <p className="text-[#A1A1AA] text-sm leading-relaxed mb-6">
                {product.description}
              </p>

              {/* Specs */}
              <div className="space-y-3 mb-6">
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-sm text-[#52525B]">Category</span>
                  <span className="text-sm text-white">{product.category}</span>
                </div>
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-sm text-[#52525B]">Form</span>
                  <span className="text-sm text-white">{product.form}</span>
                </div>
                <div className="flex items-center justify-between py-2 border-b border-white/5">
                  <span className="text-sm text-[#52525B]">Purity</span>
                  <span className="text-sm text-[#34C759]">99%+</span>
                </div>
                <div className="flex items-center gap-2 py-2">
                  <FileCheck className="w-4 h-4 text-[#34C759]" />
                  <span className="text-sm text-[#A1A1AA]">COA Available</span>
                </div>

                {/* Trial Data Button */}
                <div className="pt-2">
                  {(() => {
                    const trialUrl = priceOverride?.trialDataUrl || `https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(product.name + ' peptide')}`;
                    return (
                      <a
                        href={trialUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-2 bg-[#1C1C1E] border border-white/10 px-3 py-2 text-xs font-semibold text-[#A1A1AA] hover:text-[#FF3B30] hover:border-[#FF3B30]/30 transition-all"
                        data-testid="trial-data-link"
                      >
                        <BookOpen className="w-3.5 h-3.5" />
                        View Trial Data
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    );
                  })()}
                </div>

                {/* Price Match Tool */}
                {customerToken && (
                  <PriceMatchTool
                    product={product}
                    customerTier={customerTier}
                    token={customerToken}
                    onPriceMatched={handleLocalPriceMatch}
                    totalMatches={totalMatches}
                  />
                )}
              </div>
            </div>
          </div>

          {/* Purchase Options */}
          <div className="bg-[#050505] border border-white/10 p-6">
            <h4 className="text-sm font-semibold text-white uppercase tracking-wide mb-4">
              Purchase Options
            </h4>

            {/* Purchase mode toggle */}
            {!isBulkOnly && hasBulkPricing && (
              <div className="flex gap-2 mb-4">
                <button
                  onClick={() => { if (!variantStock || variantStock.individualInStock !== false) setPurchaseMode('single'); }}
                  disabled={variantStock?.individualInStock === false}
                  className={`flex-1 py-3 px-4 text-sm font-semibold transition-all ${
                    variantStock?.individualInStock === false ? 'bg-[#1C1C1E] text-[#52525B] cursor-not-allowed line-through' :
                    purchaseMode === 'single' ? 'bg-[#FF3B30] text-white' : 'bg-[#1C1C1E] text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Single Unit {variantStock?.individualInStock === false && '(OOS)'}
                </button>
                <button
                  onClick={() => { if (!variantStock || variantStock.bulkInStock !== false) setPurchaseMode('bulk'); }}
                  disabled={variantStock?.bulkInStock === false}
                  className={`flex-1 py-3 px-4 text-sm font-semibold transition-all ${
                    variantStock?.bulkInStock === false ? 'bg-[#1C1C1E] text-[#52525B] cursor-not-allowed line-through' :
                    purchaseMode === 'bulk' ? 'bg-[#FF3B30] text-white' : 'bg-[#1C1C1E] text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Bulk Order {variantStock?.bulkInStock === false && '(OOS)'}
                </button>
              </div>
            )}

            {/* Bulk quantity selector */}
            {(isBulkOnly || purchaseMode === 'bulk') && (
              <div className="mb-4">
                <label className="block text-sm text-[#A1A1AA] mb-2">Select Quantity</label>
                <Select value={bulkQuantity} onValueChange={setBulkQuantity}>
                  <SelectTrigger className="w-full bg-[#1C1C1E] border-white/10 h-12 rounded-none">
                    <SelectValue placeholder="Select quantity" />
                  </SelectTrigger>
                  <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                    {[10, 20, 30, 40, 50].map(qty => (
                      <SelectItem key={qty} value={String(qty)} className="hover:bg-[#FF3B30]/10">
                        {qty} units
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            )}

            {/* Price display */}
            <div className="flex items-center justify-between py-4 border-t border-white/10">
              <div>
                <p className="text-sm text-[#A1A1AA]">{getQuantityDisplay()}</p>
                {!isBulkOnly && purchaseMode === 'single' && hasBulkPricing && (
                  <p className="text-xs text-[#52525B]">Bulk: 10 for ${activeBulk}</p>
                )}
              </div>
              <div className="text-right">
                {/* Price Match active */}
                {activeMatch?.matchedPrice && purchaseMode === 'single' && !isBulkOnly ? (
                  <div data-testid="price-match-price-display">
                    <p className="text-sm text-[#52525B] line-through">${getDisplayPrice()}</p>
                    <p className="text-3xl font-bold text-[#FFD700]">${activeMatch.matchedPrice.toFixed(2)}</p>
                    <span className="text-[10px] font-bold text-[#FFD700] bg-[#FFD700]/20 px-1.5 py-0.5">
                      PRICE MATCHED
                    </span>
                  </div>
                ) : onSale && ((purchaseMode === 'single' && !isBulkOnly && singleDown) || ((isBulkOnly || purchaseMode === 'bulk') && bulkDown)) ? (
                  <div>
                    <p className="text-sm text-[#52525B] line-through">${getOriginalPrice()}</p>
                    <p className="text-3xl font-bold text-[#FF3B30]">${getDisplayPrice()}</p>
                    <span className="text-xs font-bold text-[#FFD700] bg-[#FFD700]/20 px-1.5 py-0.5">
                      SAVE {(purchaseMode === 'single' && !isBulkOnly) ? singlePct : bulkPct}%
                    </span>
                  </div>
                ) : (
                  <p className="text-3xl font-bold text-white">${getDisplayPrice()}</p>
                )}
                {(isBulkOnly || purchaseMode === 'bulk') && (
                  <p className="text-xs text-[#A1A1AA]">${(activeBulk / 10).toFixed(0)}/unit</p>
                )}
              </div>
            </div>

            {/* Add to Cart Button */}
            <div className="space-y-2">
              {outOfStock ? (
                <div>
                  <Button
                    disabled
                    className="w-full h-14 text-base font-bold tracking-wide rounded-none bg-[#333] text-[#666] cursor-not-allowed"
                    data-testid="out-of-stock-btn"
                  >
                    OUT OF STOCK
                  </Button>
                  {stockInfo?.restockDate && (
                    <div className="flex items-center justify-center gap-2 mt-2 text-xs text-[#FF9500]" data-testid="restock-date">
                      <Clock className="w-3.5 h-3.5" />
                      Expected back: {new Date(stockInfo.restockDate).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                    </div>
                  )}
                </div>
              ) : (
                <Button
                  onClick={handleAddToCart}
                  disabled={addedToCart}
                  className={`w-full h-14 text-base font-bold tracking-wide rounded-none transition-all ${
                    addedToCart 
                      ? 'bg-[#34C759] hover:bg-[#34C759] text-white' 
                      : 'bg-[#FF3B30] hover:bg-[#D62F24] text-white btn-glow'
                  }`}
                  data-testid="add-to-cart-btn"
                >
                  {addedToCart ? (
                    <>
                      <Check className="w-5 h-5 mr-2" />
                      ADDED TO CART!
                    </>
                  ) : (
                    <>
                      <ShoppingCart className="w-5 h-5 mr-2" />
                      ADD TO CART
                    </>
                  )}
                </Button>
              )}
              
              {addedToCart && (
                <Button
                  onClick={handleViewCart}
                  variant="outline"
                  className="w-full h-10 border-white/20 text-white rounded-none"
                >
                  View Cart
                </Button>
              )}
            </div>

            {/* Note about ordering */}
            <p className="text-xs text-[#52525B] text-center mt-4">
              Checkout with secure payment at redpep.shop
            </p>
          </div>

          {/* Related Products */}
          {relatedProducts.length > 0 && (
            <div className="mt-6" data-testid="related-products-section">
              <h4 className="text-sm font-semibold text-white uppercase tracking-wide mb-3">
                Related Products
              </h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {relatedProducts.map(rp => (
                  <button
                    key={rp.id}
                    onClick={() => onViewRelated?.(rp)}
                    className="bg-[#050505] border border-white/5 hover:border-[#FF3B30]/30 p-3 transition-all text-left group"
                    data-testid={`related-product-${rp.id}`}
                  >
                    <div className="aspect-square mb-2 overflow-hidden">
                      <ProductImage productId={rp.id} product={rp} alt={rp.name} />
                    </div>
                    <p className="text-xs font-semibold text-white truncate group-hover:text-[#FF3B30] transition-colors">
                      {rp.name}
                    </p>
                    <p className="text-[10px] text-[#52525B]">{rp.dosage}</p>
                    <p className="text-xs text-[#FF3B30] font-bold mt-1">
                      ${rp.singlePrice || (rp.bulkPrice / 10).toFixed(0)}/ea
                    </p>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Product Reviews */}
          <div className="mt-6" data-testid="product-reviews-section">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-sm font-semibold text-white uppercase tracking-wide">
                Customer Reviews
              </h4>
              {reviewCount > 0 && (
                <div className="flex items-center gap-2" data-testid="product-avg-rating">
                  <div className="flex gap-0.5">
                    {[1,2,3,4,5].map(i => (
                      <Star key={i} className={`w-3.5 h-3.5 ${i <= Math.round(reviewAvg) ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                    ))}
                  </div>
                  <span className="text-sm font-bold text-[#FF9500]">{reviewAvg}</span>
                  <span className="text-xs text-[#52525B]">({reviewCount} review{reviewCount !== 1 ? 's' : ''})</span>
                </div>
              )}
            </div>
            {productReviews.length > 0 ? (
              <div className="space-y-3 max-h-60 overflow-y-auto">
                {productReviews.map(review => (
                  <div key={review.id} className="bg-[#050505] border border-white/5 p-4" data-testid={`product-review-${review.id}`}>
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <div className="w-6 h-6 bg-[#FF3B30]/20 text-[#FF3B30] text-xs font-bold flex items-center justify-center">
                          {review.firstName?.[0]}{review.lastName?.[0]}
                        </div>
                        <span className="text-xs text-[#A1A1AA]">{review.firstName} {review.lastName?.[0]}.</span>
                        <div className="flex gap-0.5">
                          {[1,2,3,4,5].map(i => (
                            <Star key={i} className={`w-3 h-3 ${i <= review.rating ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                          ))}
                        </div>
                        {review.verifiedPurchase && (
                          <span className="bg-[#34C759]/15 text-[#34C759] text-[9px] font-bold uppercase px-1.5 py-0.5 tracking-wider" data-testid="verified-badge">Verified Buyer</span>
                        )}
                      </div>
                      <span className="text-[10px] text-[#52525B]">{review.createdAt?.slice(0, 10)}</span>
                    </div>
                    <p className="text-sm text-[#D4D4D8] leading-relaxed">{review.text}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-[#52525B] text-center py-4 bg-[#050505] border border-white/5">
                No reviews yet for this product. Be the first to leave a review!
              </p>
            )}
          </div>

          {/* Disclaimer */}
          <div className="mt-6 p-4 bg-[#FF3B30]/5 border border-[#FF3B30]/20">
            <div className="flex items-start gap-3">
              <AlertTriangle className="w-5 h-5 text-[#FF3B30] flex-shrink-0 mt-0.5" />
              <p className="text-xs text-[#A1A1AA]">
                <span className="text-[#FF3B30] font-semibold">FOR RESEARCH PURPOSES ONLY.</span>{' '}
                NOT FOR HUMAN CONSUMPTION. All products are intended strictly for in-vitro 
                research and laboratory use only.
              </p>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default ProductDetailModal;
