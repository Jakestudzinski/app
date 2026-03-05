import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import { X, ShoppingCart, Trash2, Plus, Minus, ArrowRight, Crown, Info } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { Button } from './ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from './ui/tooltip';
import ProductImage from './ProductImage';

export const CartSlideout = () => {
  const { 
    items, 
    isCartOpen, 
    setIsCartOpen, 
    removeFromCart, 
    updateQuantity,
    getSubtotal,
    getShipping,
    getTotal,
    getItemCount
  } = useCart();

  return (
    <AnimatePresence>
      {isCartOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setIsCartOpen(false)}
            className="fixed inset-0 bg-black/60 z-50"
          />

          {/* Slideout panel */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="fixed right-0 top-0 h-full w-full max-w-md bg-[#0A0A0A] border-l border-white/10 z-50 flex flex-col"
            data-testid="cart-slideout"
          >
            {/* Header */}
            <div className="p-4 border-b border-white/10 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ShoppingCart className="w-5 h-5 text-[#FF3B30]" />
                <h2 className="text-lg font-bold text-white">Your Cart</h2>
                <span className="bg-[#FF3B30] text-white text-xs px-2 py-0.5 rounded-full">
                  {getItemCount()}
                </span>
              </div>
              <button
                onClick={() => setIsCartOpen(false)}
                className="p-2 hover:bg-white/5 transition-colors"
                data-testid="close-cart-btn"
              >
                <X className="w-5 h-5 text-[#A1A1AA]" />
              </button>
            </div>

            {/* Items */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {items.length === 0 ? (
                <div className="text-center py-12">
                  <ShoppingCart className="w-16 h-16 text-[#52525B] mx-auto mb-4" />
                  <p className="text-[#A1A1AA] mb-4">Your cart is empty</p>
                  <Button
                    onClick={() => setIsCartOpen(false)}
                    variant="outline"
                    className="border-white/20 text-white rounded-none"
                  >
                    Continue Shopping
                  </Button>
                </div>
              ) : (
                items.map((item, index) => (
                  <motion.div
                    key={`${item.id}-${item.isBulk}-${item.bulkQty}`}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="bg-[#1C1C1E] border border-white/5 p-4"
                  >
                    <div className="flex gap-4">
                      {/* Image */}
                      <div className="w-20 h-20 bg-[#050505] flex-shrink-0 overflow-hidden">
                        <ProductImage
                          productId={item.id}
                          product={item}
                          alt={item.name}
                        />
                      </div>

                      {/* Details */}
                      <div className="flex-1 min-w-0">
                        <h3 className="text-white font-semibold truncate">
                          {item.name}
                        </h3>
                        <p className="text-xs text-[#A1A1AA]">
                          {item.dosage}
                          {item.isBulk && ` × ${item.bulkQty} units`}
                        </p>
                        {item.isBulk && (
                          <span className="inline-block mt-1 text-[10px] bg-[#FF9500]/20 text-[#FF9500] px-2 py-0.5">
                            BULK
                          </span>
                        )}
                        {item.priceMatched && (
                          <div className="mt-1">
                            <span className="inline-flex items-center gap-1 text-[10px] bg-[#FFD700]/20 text-[#FFD700] px-2 py-0.5" data-testid={`cart-price-matched-${item.id}`}>
                              <Crown className="w-3 h-3" /> PRICE MATCHED
                            </span>
                            {item.originalPrice && (
                              <span className="text-[10px] text-[#52525B] line-through ml-2">${item.originalPrice.toFixed(2)}</span>
                            )}
                          </div>
                        )}
                        <p className={`font-bold mt-2 ${item.priceMatched ? 'text-[#FFD700]' : 'text-[#FF3B30]'}`}>
                          ${item.price.toFixed(2)}
                        </p>
                      </div>
                    </div>

                    {/* Quantity controls */}
                    <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/5">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => updateQuantity(item.id, item.isBulk, item.bulkQty, item.quantity - 1)}
                          className="w-8 h-8 bg-[#050505] flex items-center justify-center hover:bg-[#FF3B30]/20 transition-colors"
                          data-testid={`decrease-qty-${item.id}`}
                        >
                          <Minus className="w-4 h-4 text-white" />
                        </button>
                        <span className="w-8 text-center text-white font-semibold">
                          {item.quantity}
                        </span>
                        <button
                          onClick={() => updateQuantity(item.id, item.isBulk, item.bulkQty, item.quantity + 1)}
                          className="w-8 h-8 bg-[#050505] flex items-center justify-center hover:bg-[#FF3B30]/20 transition-colors"
                          data-testid={`increase-qty-${item.id}`}
                        >
                          <Plus className="w-4 h-4 text-white" />
                        </button>
                      </div>
                      <button
                        onClick={() => removeFromCart(item.id, item.isBulk, item.bulkQty)}
                        className="p-2 text-[#52525B] hover:text-[#FF3B30] transition-colors"
                        data-testid={`remove-item-${item.id}`}
                      >
                        <Trash2 className="w-5 h-5" />
                      </button>
                    </div>
                  </motion.div>
                ))
              )}
            </div>

            {/* Footer with totals */}
            {items.length > 0 && (
              <div className="border-t border-white/10 p-4 space-y-4">
                <div className="space-y-2">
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
                            <Info className="w-3 h-3 text-[#52525B] hover:text-[#A1A1AA] cursor-help transition-colors" data-testid="slideout-shipping-tooltip-trigger" />
                          </TooltipTrigger>
                          <TooltipContent side="top" className="bg-[#1C1C1E] border border-white/10 text-white p-3 max-w-[220px]" data-testid="slideout-shipping-tooltip">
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
                    <span className="text-white">${getShipping().toFixed(2)}</span>
                  </div>
                  <p className="text-[10px] text-[#52525B]" data-testid="slideout-processing-notice">
                    Please allow up to 2 days for processing.
                  </p>
                  <div className="flex justify-between text-lg font-bold pt-2 border-t border-white/10">
                    <span className="text-white">Total</span>
                    <span className="text-[#FF3B30]">${getTotal().toFixed(2)}</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <Link to="/checkout" onClick={() => setIsCartOpen(false)}>
                    <Button
                      className="w-full bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-12 font-bold btn-glow"
                      data-testid="checkout-btn"
                    >
                      CHECKOUT
                      <ArrowRight className="w-5 h-5 ml-2" />
                    </Button>
                  </Link>
                  <Link to="/cart" onClick={() => setIsCartOpen(false)}>
                    <Button
                      variant="outline"
                      className="w-full border-white/20 text-white rounded-none h-10"
                    >
                      View Full Cart
                    </Button>
                  </Link>
                </div>
              </div>
            )}
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
};

export default CartSlideout;
