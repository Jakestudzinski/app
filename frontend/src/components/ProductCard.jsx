import { useState } from 'react';
import { motion } from 'framer-motion';
import { FlaskConical, FileCheck, Beaker, ShoppingCart, Check, Clock, BookOpen, ExternalLink, Star } from 'lucide-react';
import { Button } from './ui/button';
import { useCart } from '../context/CartContext';
import { getProductImage } from '../data/productImages';
import ProductImage from './ProductImage';

export const ProductCard = ({ product, index, onViewDetails, outOfStock = false, lowStock = false, priceOverride, stockInfo, rating, variantStock }) => {
  const [addedToCart, setAddedToCart] = useState(false);
  const { addToCart } = useCart();
  
  const isBulkOnly = product.purchaseType === 'bulk-only';
  const onSale = priceOverride?.onSale || false;
  const displayName = priceOverride?.displayName || product.name;
  const isNew = product.dateAdded && (Date.now() - new Date(product.dateAdded).getTime()) < 30 * 24 * 60 * 60 * 1000;

  // Determine if the quick add button should be disabled based on variant stock
  const isQuickAddDisabled = (() => {
    if (outOfStock) return true;
    if (!variantStock) return false;
    if (isBulkOnly) return !variantStock.bulkInStock;
    return !variantStock.individualInStock;
  })();

  const displaySingle = priceOverride?.singlePrice ?? product.singlePrice;
  const displayBulk = priceOverride?.bulkPrice ?? product.bulkPrice;
  const singleDown = priceOverride?.singlePrice != null && priceOverride.singlePrice < product.singlePrice;
  const bulkDown = priceOverride?.bulkPrice != null && priceOverride.bulkPrice < product.bulkPrice;
  const singlePct = singleDown ? Math.round((1 - displaySingle / product.singlePrice) * 100) : 0;
  const bulkPct = bulkDown ? Math.round((1 - displayBulk / product.bulkPrice) * 100) : 0;
  const showPct = onSale && (singleDown || bulkDown);

  const handleQuickAdd = (e) => {
    e.stopPropagation();
    if (isBulkOnly) {
      addToCart({ ...product, image: getProductImage(product.id).url }, 1, true, 10, displayBulk !== product.bulkPrice ? displayBulk : null);
    } else {
      addToCart({ ...product, image: getProductImage(product.id).url }, 1, false, 1, displaySingle !== product.singlePrice ? displaySingle : null);
    }
    setAddedToCart(true);
    setTimeout(() => setAddedToCart(false), 1500);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.5, delay: index * 0.05 }}
      className="bg-[#0A0A0A] border border-white/5 hover:border-[#FF3B30]/30 transition-all duration-300 group card-hover"
      data-testid={`product-card-${product.id}`}
    >
      {/* Fire overlay */}
      <div className="fire-effect">
        <span className="fire-ember" style={{ left: '15%' }} />
        <span className="fire-ember" style={{ left: '35%' }} />
        <span className="fire-ember" style={{ left: '55%' }} />
        <span className="fire-ember" style={{ left: '70%' }} />
        <span className="fire-ember" style={{ left: '85%' }} />
        <span className="fire-ember" style={{ left: '45%' }} />
      </div>
      {/* Image container */}
      <div className="product-image-container aspect-square relative overflow-hidden">
        {/* Purity badge */}
        <div className="absolute top-3 right-3 z-10 flex flex-col gap-1">
          <span className="bg-[#1C1C1E] border border-white/10 px-2 py-1 text-[10px] font-semibold text-[#34C759]">
            99%+ PURE
          </span>
          {isBulkOnly && (
            <span className="bg-[#FF6B00] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
              BULK ONLY
            </span>
          )}
          {isNew && (
            <span className="bg-[#007AFF] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
              NEW
            </span>
          )}
          {outOfStock && (
            <span className="bg-[#FF3B30] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
              OUT OF STOCK
            </span>
          )}
          {!outOfStock && variantStock && !variantStock.individualInStock && (
            <span className="bg-[#FF9500] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
              INDIVIDUAL OOS
            </span>
          )}
          {!outOfStock && variantStock && !variantStock.bulkInStock && (
            <span className="bg-[#FF9500] px-2 py-1 text-[10px] font-bold text-white tracking-wider">
              BULK OOS
            </span>
          )}
          {!outOfStock && lowStock && (
            <span className="bg-[#FF9500] px-2 py-1 text-[10px] font-bold text-white tracking-wider animate-pulse">
              LOW STOCK
            </span>
          )}
          {onSale && showPct && (
            <span className="bg-[#FFD700] px-2 py-1 text-[10px] font-black text-black tracking-wider" data-testid={`sale-badge-${product.id}`}>
              SALE {singleDown ? `-${singlePct}%` : `-${bulkPct}%`}
            </span>
          )}
        </div>

        {/* Out of stock overlay */}
        {outOfStock && (
          <div className="absolute inset-0 bg-black/50 z-[5] flex flex-col items-center justify-center gap-1">
            <span className="bg-[#FF3B30] px-4 py-2 text-sm font-bold text-white tracking-wider">OUT OF STOCK</span>
            {stockInfo?.restockDate && (
              <span className="flex items-center gap-1 text-[10px] text-[#FF9500] bg-black/70 px-2 py-1">
                <Clock className="w-3 h-3" />
                Back ~{new Date(stockInfo.restockDate).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
              </span>
            )}
          </div>
        )}

        {/* Product image */}
        <ProductImage 
          productId={product.id} 
          product={product}
          alt={product.name}
          className="group-hover:scale-105 transition-transform duration-300"
        />
      </div>

      {/* Content */}
      <div className="p-5">
        {/* Category */}
        <p className="text-[10px] text-[#A1A1AA] uppercase tracking-widest mb-2">
          {product.category}
        </p>

        {/* Name */}
        <h3 className="text-lg font-bold text-white mb-1 group-hover:text-[#FF3B30] transition-colors">
          {displayName}
        </h3>
        
        {/* Dosage */}
        <p className="text-sm text-[#52525B] mb-1">
          {product.dosage}
        </p>

        {/* Rating */}
        {rating && rating.count > 0 && (
          <div className="flex items-center gap-1.5 mb-3" data-testid={`product-rating-${product.id}`}>
            <div className="flex gap-0.5">
              {[1,2,3,4,5].map(i => (
                <Star key={i} className={`w-3 h-3 ${i <= Math.round(rating.avg) ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
              ))}
            </div>
            <span className="text-xs text-[#FF9500] font-bold">{rating.avg}</span>
            <span className="text-[10px] text-[#52525B]">({rating.count})</span>
          </div>
        )}
        {(!rating || rating.count === 0) && <div className="mb-3" />}

        {/* Description */}
        <p className="text-sm text-[#A1A1AA] mb-4 line-clamp-2">
          {product.description}
        </p>

        {/* Specs */}
        <div className="flex items-center gap-4 mb-4 text-xs text-[#52525B]">
          <span className="flex items-center gap-1">
            <Beaker className="w-3 h-3" />
            {product.form}
          </span>
        </div>

        {/* Price */}
        <div className="flex items-center justify-between mb-4">
          <div>
            <span className="text-xs text-[#A1A1AA]">
              {isBulkOnly ? 'Bulk Price' : 'From'}
            </span>
            {onSale && singleDown && !isBulkOnly ? (
              <div className="flex items-center gap-2">
                <p className="text-sm text-[#52525B] line-through">${product.singlePrice}</p>
                <p className="text-xl font-bold text-[#FF3B30]">${displaySingle}</p>
              </div>
            ) : onSale && bulkDown && isBulkOnly ? (
              <div className="flex items-center gap-2">
                <p className="text-sm text-[#52525B] line-through">${product.bulkPrice}/10</p>
                <p className="text-xl font-bold text-[#FF3B30]">${displayBulk}/10</p>
              </div>
            ) : (
              <p className="text-xl font-bold text-white">{isBulkOnly ? `$${displayBulk}/10` : `$${displaySingle}`}</p>
            )}
            {!isBulkOnly && displayBulk && (
              <p className="text-xs text-[#52525B]">
                {onSale && bulkDown ? (
                  <>or 10 for <span className="line-through">${product.bulkPrice}</span> <span className="text-[#FF3B30] font-bold">${displayBulk}</span></>
                ) : (
                  <>or 10 for ${displayBulk}</>
                )}
              </p>
            )}
          </div>
        </div>

        {/* Buttons */}
        <div className="flex gap-2">
          <Button 
            onClick={() => onViewDetails(product)}
            variant="outline"
            className="flex-1 border-white/10 hover:border-[#FF3B30] text-white rounded-none h-10 text-sm font-semibold"
            data-testid={`view-product-${product.id}`}
          >
            Details
          </Button>
          {isQuickAddDisabled ? (
            <Button 
              disabled
              className="flex-1 rounded-none h-10 text-sm font-semibold bg-[#333] text-[#666] cursor-not-allowed"
              data-testid={`add-cart-${product.id}`}
            >
              {outOfStock ? 'Unavailable' : 'Out of Stock'}
            </Button>
          ) : (
            <Button 
              onClick={handleQuickAdd}
              disabled={addedToCart}
              className={`flex-1 rounded-none h-10 text-sm font-semibold transition-all ${
                addedToCart 
                  ? 'bg-[#34C759] hover:bg-[#34C759] text-white' 
                  : 'bg-[#FF3B30] hover:bg-[#D62F24] text-white'
              }`}
              data-testid={`add-cart-${product.id}`}
            >
              {addedToCart ? (
                <Check className="w-4 h-4" />
              ) : (
                <>
                  <ShoppingCart className="w-4 h-4 mr-1" />
                  Add
                </>
              )}
            </Button>
          )}
        </div>

        {/* Trial Data Button */}
        <a
          href={priceOverride?.trialDataUrl || `https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(product.name + ' peptide')}`}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center justify-center gap-1.5 w-full mt-2 py-1.5 text-[10px] font-semibold text-[#A1A1AA] hover:text-[#FF3B30] bg-[#1C1C1E] border border-white/5 hover:border-[#FF3B30]/30 transition-all"
          data-testid={`trial-data-${product.id}`}
        >
          <BookOpen className="w-3 h-3" />
          View Trial Data
          <ExternalLink className="w-2.5 h-2.5" />
        </a>

        {/* COA indicator */}
        <div className="mt-4 pt-4 border-t border-white/5 flex items-center gap-2 text-xs text-[#A1A1AA]">
          <FileCheck className="w-4 h-4 text-[#34C759]" />
          COA Available
        </div>
      </div>
    </motion.div>
  );
};

export default ProductCard;
