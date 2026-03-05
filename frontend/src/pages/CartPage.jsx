import { useState } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { ShoppingCart, Trash2, Plus, Minus, ArrowRight, ArrowLeft, AlertTriangle, Info } from 'lucide-react';
import { useCart } from '../context/CartContext';
import { SEOHead } from '../components/SEOHead';
import { Button } from '../components/ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '../components/ui/tooltip';
import ProductImage from '../components/ProductImage';

export const CartPage = () => {
  const { 
    items, 
    removeFromCart, 
    updateQuantity,
    clearCart,
    getSubtotal,
    getShipping,
    getTotal,
    SHIPPING_RATE
  } = useCart();

  return (
    <div className="min-h-screen py-12" data-testid="cart-page">
      <SEOHead path="/cart" />
      <div className="max-w-6xl mx-auto px-4 md:px-8">
        {/* Page header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">
            Shopping Cart
          </p>
          <h1 className="text-4xl md:text-5xl font-bold text-white">
            YOUR CART
          </h1>
        </motion.div>

        {items.length === 0 ? (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center py-20 bg-[#0A0A0A] border border-white/10"
          >
            <ShoppingCart className="w-20 h-20 text-[#52525B] mx-auto mb-6" />
            <h2 className="text-2xl font-bold text-white mb-2">Your cart is empty</h2>
            <p className="text-[#A1A1AA] mb-8">Add some research peptides to get started</p>
            <Link to="/shop">
              <Button className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none px-8 h-12 font-bold">
                <ArrowLeft className="w-5 h-5 mr-2" />
                BROWSE PRODUCTS
              </Button>
            </Link>
          </motion.div>
        ) : (
          <div className="grid lg:grid-cols-3 gap-8">
            {/* Cart items */}
            <div className="lg:col-span-2 space-y-4">
              {/* Header row */}
              <div className="hidden md:grid grid-cols-12 gap-4 px-4 py-2 text-sm text-[#A1A1AA] uppercase tracking-wide">
                <div className="col-span-6">Product</div>
                <div className="col-span-2 text-center">Price</div>
                <div className="col-span-2 text-center">Quantity</div>
                <div className="col-span-2 text-right">Total</div>
              </div>

              {items.map((item, index) => (
                <motion.div
                  key={`${item.id}-${item.isBulk}-${item.bulkQty}`}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="bg-[#0A0A0A] border border-white/10 p-4"
                  data-testid={`cart-item-${item.id}`}
                >
                  <div className="grid md:grid-cols-12 gap-4 items-center">
                    {/* Product info */}
                    <div className="md:col-span-6 flex gap-4">
                      <div className="w-24 h-24 bg-[#050505] flex-shrink-0 overflow-hidden">
                        <ProductImage
                          productId={item.id}
                          product={item}
                          alt={item.name}
                        />
                      </div>
                      <div>
                        <h3 className="text-white font-semibold">{item.name}</h3>
                        <p className="text-sm text-[#A1A1AA]">{item.dosage}</p>
                        {item.isBulk && (
                          <span className="inline-block mt-1 text-[10px] bg-[#FF9500]/20 text-[#FF9500] px-2 py-0.5">
                            BULK × {item.bulkQty} units
                          </span>
                        )}
                        <button
                          onClick={() => removeFromCart(item.id, item.isBulk, item.bulkQty)}
                          className="mt-2 text-sm text-[#52525B] hover:text-[#FF3B30] flex items-center gap-1 transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                          Remove
                        </button>
                      </div>
                    </div>

                    {/* Price */}
                    <div className="md:col-span-2 text-center">
                      <span className="md:hidden text-[#A1A1AA] text-sm">Price: </span>
                      <span className="text-white font-semibold">${item.price.toFixed(2)}</span>
                    </div>

                    {/* Quantity */}
                    <div className="md:col-span-2 flex justify-center">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => updateQuantity(item.id, item.isBulk, item.bulkQty, item.quantity - 1)}
                          className="w-8 h-8 bg-[#1C1C1E] flex items-center justify-center hover:bg-[#FF3B30]/20 transition-colors"
                        >
                          <Minus className="w-4 h-4 text-white" />
                        </button>
                        <span className="w-10 text-center text-white font-semibold">
                          {item.quantity}
                        </span>
                        <button
                          onClick={() => updateQuantity(item.id, item.isBulk, item.bulkQty, item.quantity + 1)}
                          className="w-8 h-8 bg-[#1C1C1E] flex items-center justify-center hover:bg-[#FF3B30]/20 transition-colors"
                        >
                          <Plus className="w-4 h-4 text-white" />
                        </button>
                      </div>
                    </div>

                    {/* Total */}
                    <div className="md:col-span-2 text-right">
                      <span className="md:hidden text-[#A1A1AA] text-sm">Total: </span>
                      <span className="text-[#FF3B30] font-bold text-lg">
                        ${(item.price * item.quantity).toFixed(2)}
                      </span>
                    </div>
                  </div>
                </motion.div>
              ))}

              {/* Clear cart button */}
              <div className="flex justify-between items-center pt-4">
                <Link to="/shop">
                  <Button variant="outline" className="border-white/20 text-white rounded-none">
                    <ArrowLeft className="w-4 h-4 mr-2" />
                    Continue Shopping
                  </Button>
                </Link>
                <Button
                  variant="ghost"
                  onClick={clearCart}
                  className="text-[#52525B] hover:text-[#FF3B30]"
                >
                  <Trash2 className="w-4 h-4 mr-2" />
                  Clear Cart
                </Button>
              </div>
            </div>

            {/* Order summary */}
            <div className="lg:col-span-1">
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="bg-[#0A0A0A] border border-white/10 p-6 sticky top-24"
              >
                <h2 className="text-xl font-bold text-white mb-6">Order Summary</h2>

                <div className="space-y-4 mb-6">
                  <div className="flex justify-between">
                    <span className="text-[#A1A1AA]">Subtotal</span>
                    <span className="text-white font-semibold">${getSubtotal().toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-[#A1A1AA] flex items-center gap-1.5">
                      Shipping
                      <TooltipProvider delayDuration={200}>
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <Info className="w-3.5 h-3.5 text-[#52525B] hover:text-[#A1A1AA] cursor-help transition-colors" data-testid="shipping-info-tooltip-trigger" />
                          </TooltipTrigger>
                          <TooltipContent side="top" className="bg-[#1C1C1E] border border-white/10 text-white p-3 max-w-[220px]" data-testid="shipping-info-tooltip">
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
                    <span className="text-white font-semibold">${getShipping().toFixed(2)}</span>
                  </div>
                  <p className="text-xs text-[#52525B]">
                    Flat rate shipping: ${SHIPPING_RATE} for all US orders
                  </p>
                  <p className="text-[10px] text-[#52525B]" data-testid="processing-notice">
                    Please allow up to 2 days for processing.
                  </p>
                  <div className="border-t border-white/10 pt-4">
                    <div className="flex justify-between">
                      <span className="text-white font-bold text-lg">Total</span>
                      <span className="text-[#FF3B30] font-bold text-2xl">${getTotal().toFixed(2)}</span>
                    </div>
                  </div>
                </div>

                <Link to="/checkout">
                  <Button
                    className="w-full bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-14 font-bold text-base btn-glow"
                    data-testid="proceed-checkout-btn"
                  >
                    PROCEED TO CHECKOUT
                    <ArrowRight className="w-5 h-5 ml-2" />
                  </Button>
                </Link>

                {/* Research disclaimer */}
                <div className="mt-6 p-4 bg-[#FF3B30]/5 border border-[#FF3B30]/20">
                  <div className="flex items-start gap-2">
                    <AlertTriangle className="w-4 h-4 text-[#FF3B30] flex-shrink-0 mt-0.5" />
                    <p className="text-[10px] text-[#A1A1AA]">
                      All products are for research purposes only. Not for human consumption.
                    </p>
                  </div>
                </div>
              </motion.div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CartPage;
