import { createContext, useContext, useState, useEffect, useCallback } from 'react';

const CartContext = createContext(null);
const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

const SHIPPING_RATE = 15;
const FREE_SHIPPING_THRESHOLD = 200;

export const CartProvider = ({ children }) => {
  const [items, setItems] = useState([]);
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const [livePricing, setLivePricing] = useState({});

  // Fetch live pricing from API
  const fetchPricing = useCallback(async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/pricing`);
      if (res.ok) {
        const data = await res.json();
        const map = {};
        (data.pricing || []).forEach(p => { map[p.productId] = p; });
        setLivePricing(map);
      }
    } catch {}
  }, []);

  useEffect(() => { fetchPricing(); }, [fetchPricing]);

  // Load cart from localStorage on mount
  useEffect(() => {
    const savedCart = localStorage.getItem('redpep_cart');
    if (savedCart) {
      try {
        setItems(JSON.parse(savedCart));
      } catch (e) {
        console.error('Error loading cart:', e);
      }
    }
    setIsLoaded(true);
  }, []);

  // Save cart to localStorage whenever it changes (but only after initial load)
  useEffect(() => {
    if (isLoaded) {
      localStorage.setItem('redpep_cart', JSON.stringify(items));
    }
  }, [items, isLoaded]);

  // Resolve the actual price for a product (sale price > override > base price)
  const resolvePrice = useCallback((product, isBulk, bulkQty, overridePrice) => {
    if (overridePrice != null) return overridePrice;
    const lp = livePricing[product.id];
    if (isBulk) {
      const salePrice = lp?.bulkPrice;
      return salePrice != null ? salePrice * (bulkQty / 10) : product.bulkPrice * (bulkQty / 10);
    }
    const salePrice = lp?.singlePrice;
    return salePrice != null ? salePrice : product.singlePrice;
  }, [livePricing]);

  const addToCart = (product, quantity = 1, isBulk = false, bulkQty = 10, overridePrice = null) => {
    const price = resolvePrice(product, isBulk, bulkQty, overridePrice);
    const basePrice = isBulk ? product.bulkPrice * (bulkQty / 10) : product.singlePrice;
    const isOverridden = overridePrice != null || price !== basePrice;

    setItems(prevItems => {
      const existingIndex = prevItems.findIndex(
        item => item.id === product.id && item.isBulk === isBulk && item.bulkQty === bulkQty
      );

      if (existingIndex > -1) {
        const updated = [...prevItems];
        updated[existingIndex] = {
          ...updated[existingIndex],
          quantity: updated[existingIndex].quantity + quantity,
          price,
          ...(isOverridden && { originalPrice: basePrice }),
        };
        return updated;
      }

      return [...prevItems, {
        id: product.id,
        name: product.name,
        dosage: product.dosage,
        price,
        quantity,
        isBulk,
        bulkQty: isBulk ? bulkQty : 1,
        image: product.image,
        category: product.category,
        ...(isOverridden && { originalPrice: basePrice }),
      }];
    });
  };

  const removeFromCart = (itemId, isBulk, bulkQty) => {
    setItems(prevItems => 
      prevItems.filter(item => 
        !(item.id === itemId && item.isBulk === isBulk && item.bulkQty === bulkQty)
      )
    );
  };

  const updateQuantity = (itemId, isBulk, bulkQty, newQuantity) => {
    if (newQuantity < 1) {
      removeFromCart(itemId, isBulk, bulkQty);
      return;
    }

    setItems(prevItems =>
      prevItems.map(item =>
        item.id === itemId && item.isBulk === isBulk && item.bulkQty === bulkQty
          ? { ...item, quantity: newQuantity }
          : item
      )
    );
  };

  const clearCart = () => {
    setItems([]);
  };

  // Sync cart prices with live pricing whenever pricing data updates
  useEffect(() => {
    if (!isLoaded || Object.keys(livePricing).length === 0) return;
    setItems(prev => {
      let changed = false;
      const updated = prev.map(item => {
        // Don't override price-matched items (those have a specific negotiated price)
        if (item.priceMatched) return item;
        const lp = livePricing[item.id];
        if (!lp) return item;
        const newPrice = item.isBulk
          ? (lp.bulkPrice != null ? lp.bulkPrice * (item.bulkQty / 10) : item.price)
          : (lp.singlePrice != null ? lp.singlePrice : item.price);
        if (newPrice !== item.price) {
          changed = true;
          return { ...item, price: newPrice };
        }
        return item;
      });
      return changed ? updated : prev;
    });
  }, [livePricing, isLoaded]);

  const getSubtotal = () => {
    return items.reduce((total, item) => total + (item.price * item.quantity), 0);
  };

  const getShipping = () => {
    if (items.length === 0) return 0;
    return getSubtotal() >= FREE_SHIPPING_THRESHOLD ? 0 : SHIPPING_RATE;
  };

  const getTotal = () => {
    return getSubtotal() + getShipping();
  };

  const getItemCount = () => {
    return items.reduce((count, item) => count + item.quantity, 0);
  };

  const value = {
    items,
    addToCart,
    removeFromCart,
    updateQuantity,
    clearCart,
    getSubtotal,
    getShipping,
    getTotal,
    getItemCount,
    isCartOpen,
    setIsCartOpen,
    SHIPPING_RATE,
    FREE_SHIPPING_THRESHOLD
  };

  return (
    <CartContext.Provider value={value}>
      {children}
    </CartContext.Provider>
  );
};

export default CartProvider;
