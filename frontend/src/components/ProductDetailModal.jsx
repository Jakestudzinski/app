import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, FlaskConical, FileCheck, Beaker, ShoppingCart, AlertTriangle, ExternalLink } from 'lucide-react';
import { Button } from './ui/button';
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
import { getWooCommerceUrl, WOOCOMMERCE_URL } from '../data/products';

export const ProductDetailModal = ({ product, isOpen, onClose }) => {
  const [purchaseMode, setPurchaseMode] = useState('single');
  const [bulkQuantity, setBulkQuantity] = useState('10');

  if (!product) return null;

  const isIndividual = product.purchaseType === 'individual';
  const isBulkOnly = product.purchaseType === 'bulk-only';
  const hasBulkPricing = product.bulkPrice !== null;
  const woocommerceUrl = getWooCommerceUrl(product);

  // Calculate price based on selection
  const getDisplayPrice = () => {
    if (isBulkOnly) {
      const multiplier = parseInt(bulkQuantity) / 10;
      return product.bulkPrice * multiplier;
    }
    if (purchaseMode === 'bulk' && hasBulkPricing) {
      const multiplier = parseInt(bulkQuantity) / 10;
      return product.bulkPrice * multiplier;
    }
    return product.singlePrice;
  };

  const getQuantityDisplay = () => {
    if (isBulkOnly || purchaseMode === 'bulk') {
      return `${bulkQuantity} units`;
    }
    return '1 unit';
  };

  const handleBuyNow = () => {
    if (woocommerceUrl) {
      window.open(woocommerceUrl, '_blank');
    } else {
      window.open(WOOCOMMERCE_URL, '_blank');
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="bg-[#0A0A0A] border border-white/10 max-w-2xl p-0 rounded-none overflow-hidden">
        {/* Top accent line */}
        <div className="h-1 bg-gradient-to-r from-[#FF3B30] to-[#FF9500]" />
        
        <div className="p-6 md:p-8">
          {/* Header */}
          <DialogHeader className="mb-6">
            <div className="flex items-start justify-between">
              <div>
                {/* Badges */}
                <div className="flex items-center gap-2 mb-3">
                  <span className="bg-gradient-to-r from-[#FF3B30] to-[#FF9500] px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-white">
                    Research Only
                  </span>
                  <span className="bg-[#1C1C1E] border border-white/10 px-2 py-1 text-[10px] font-semibold text-[#34C759]">
                    99%+ PURE
                  </span>
                  {isBulkOnly && (
                    <span className="bg-[#FF9500]/20 border border-[#FF9500]/30 px-2 py-1 text-[10px] font-semibold text-[#FF9500]">
                      BULK ONLY
                    </span>
                  )}
                </div>
                <DialogTitle className="text-2xl md:text-3xl font-bold text-white">
                  {product.name}
                </DialogTitle>
                <p className="text-[#A1A1AA] mt-1">{product.dosage}</p>
              </div>
            </div>
          </DialogHeader>

          {/* Product details grid */}
          <div className="grid md:grid-cols-2 gap-6 mb-6">
            {/* Image placeholder */}
            <div className="bg-[#050505] border border-white/5 aspect-square flex items-center justify-center relative">
              <FlaskConical className="w-24 h-24 text-[#FF3B30]/30" />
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
              </div>
            </div>
          </div>

          {/* Purchase Options */}
          <div className="bg-[#050505] border border-white/10 p-6">
            <h4 className="text-sm font-semibold text-white uppercase tracking-wide mb-4">
              Purchase Options
            </h4>

            {/* Purchase mode toggle for individual products */}
            {isIndividual && hasBulkPricing && (
              <div className="flex gap-2 mb-4">
                <button
                  onClick={() => setPurchaseMode('single')}
                  className={`flex-1 py-3 px-4 text-sm font-semibold transition-all ${
                    purchaseMode === 'single'
                      ? 'bg-[#FF3B30] text-white'
                      : 'bg-[#1C1C1E] text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Single Unit
                </button>
                <button
                  onClick={() => setPurchaseMode('bulk')}
                  className={`flex-1 py-3 px-4 text-sm font-semibold transition-all ${
                    purchaseMode === 'bulk'
                      ? 'bg-[#FF3B30] text-white'
                      : 'bg-[#1C1C1E] text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Bulk Order
                </button>
              </div>
            )}

            {/* Bulk quantity selector */}
            {(isBulkOnly || (isIndividual && purchaseMode === 'bulk' && hasBulkPricing)) && (
              <div className="mb-4">
                <label className="block text-sm text-[#A1A1AA] mb-2">
                  Select Quantity
                </label>
                <Select value={bulkQuantity} onValueChange={setBulkQuantity}>
                  <SelectTrigger className="w-full bg-[#1C1C1E] border-white/10 h-12 rounded-none">
                    <SelectValue placeholder="Select quantity" />
                  </SelectTrigger>
                  <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                    {[10, 20, 30, 40, 50].map(qty => (
                      <SelectItem 
                        key={qty} 
                        value={String(qty)}
                        className="hover:bg-[#FF3B30]/10"
                      >
                        {qty} units {isBulkOnly ? '' : `($${(product.bulkPrice * (qty / 10)).toFixed(0)})`}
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
                {isIndividual && purchaseMode === 'single' && hasBulkPricing && (
                  <p className="text-xs text-[#52525B]">
                    Bulk: 10 for ${product.bulkPrice}
                  </p>
                )}
              </div>
              <div className="text-right">
                <p className="text-3xl font-bold text-white">${getDisplayPrice()}</p>
                {(isBulkOnly || purchaseMode === 'bulk') && (
                  <p className="text-xs text-[#A1A1AA]">
                    ${(product.bulkPrice / 10).toFixed(0)}/unit
                  </p>
                )}
              </div>
            </div>

            {/* Buy Now Button */}
            <Button
              onClick={handleBuyNow}
              className="w-full mt-4 bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-14 text-base font-bold tracking-wide btn-glow"
              data-testid="buy-now-btn"
            >
              <ShoppingCart className="w-5 h-5 mr-2" />
              BUY NOW
              <ExternalLink className="w-4 h-4 ml-2" />
            </Button>

            {/* Note about ordering */}
            <p className="text-xs text-[#52525B] text-center mt-4">
              You will be redirected to our secure checkout at redpep.shop
            </p>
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
