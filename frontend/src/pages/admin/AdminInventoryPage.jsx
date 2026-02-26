import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Package, Search, RefreshCw } from 'lucide-react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { individualProducts, bulkOnlyProducts } from '../../data/products';

const allProducts = [
  ...individualProducts.map(p => ({ ...p, type: 'Individual + Bulk' })),
  ...bulkOnlyProducts.map(p => ({ ...p, type: 'Bulk Only' })),
];

export default function AdminInventoryPage() {
  const { token } = useAdminAuth();
  const [stock, setStock] = useState({});
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchStock = () => {
    setLoading(true);
    fetch(`${API}/api/admin/stock`, { headers })
      .then(r => r.json())
      .then(d => setStock(d.stock || {}))
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchStock(); }, [token]);

  const toggleStock = async (productId, currentlyInStock) => {
    const newVal = !currentlyInStock;
    setStock(prev => ({ ...prev, [productId]: newVal }));
    await fetch(`${API}/api/admin/stock/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({ inStock: newVal }),
    });
  };

  const filtered = allProducts.filter(p =>
    !search || p.name.toLowerCase().includes(search.toLowerCase()) ||
    p.dosage.toLowerCase().includes(search.toLowerCase()) ||
    p.id.toLowerCase().includes(search.toLowerCase())
  );

  const inStockCount = allProducts.filter(p => stock[p.id] !== false).length;
  const outOfStockCount = allProducts.length - inStockCount;

  return (
    <div data-testid="admin-inventory-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Inventory</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            <span className="text-[#34C759]">{inStockCount} in stock</span>
            {outOfStockCount > 0 && <span className="text-[#FF3B30]"> | {outOfStockCount} out of stock</span>}
          </p>
        </div>
        <Button variant="ghost" size="sm" onClick={fetchStock} className="text-[#A1A1AA]">
          <RefreshCw className="w-4 h-4" />
        </Button>
      </div>

      {/* Search */}
      <div className="relative mb-6">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
        <Input
          placeholder="Search products..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="bg-[#0A0A0A] border-white/10 rounded-none pl-10 text-white h-9"
          data-testid="inventory-search"
        />
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : (
        <div className="space-y-1">
          {/* Header */}
          <div className="grid grid-cols-12 gap-4 px-4 py-2 text-[10px] text-[#52525B] uppercase tracking-wider">
            <div className="col-span-4">Product</div>
            <div className="col-span-2">Type</div>
            <div className="col-span-2">Price</div>
            <div className="col-span-2">Status</div>
            <div className="col-span-2">Action</div>
          </div>

          {filtered.map(product => {
            const isInStock = stock[product.id] !== false;
            return (
              <div
                key={product.id}
                className={`grid grid-cols-12 gap-4 px-4 py-3 items-center border border-white/5 ${!isInStock ? 'bg-[#FF3B30]/5' : 'bg-[#0A0A0A]'}`}
                data-testid={`inventory-row-${product.id}`}
              >
                <div className="col-span-4 flex items-center gap-3">
                  <Package className={`w-4 h-4 flex-shrink-0 ${isInStock ? 'text-[#34C759]' : 'text-[#FF3B30]'}`} />
                  <div>
                    <p className="text-sm font-semibold text-white">{product.name}</p>
                    <p className="text-xs text-[#52525B]">{product.dosage}</p>
                  </div>
                </div>
                <div className="col-span-2">
                  <span className={`text-xs px-2 py-0.5 ${product.type === 'Bulk Only' ? 'bg-[#FF6B00]/20 text-[#FF6B00]' : 'bg-white/5 text-[#A1A1AA]'}`}>
                    {product.type}
                  </span>
                </div>
                <div className="col-span-2 text-sm text-white">
                  ${product.singlePrice || product.bulkPrice}
                </div>
                <div className="col-span-2">
                  <span className={`text-xs font-bold px-2 py-1 ${isInStock ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF3B30]/20 text-[#FF3B30]'}`}>
                    {isInStock ? 'IN STOCK' : 'OUT OF STOCK'}
                  </span>
                </div>
                <div className="col-span-2">
                  <button
                    onClick={() => toggleStock(product.id, isInStock)}
                    className={`text-xs font-semibold px-3 py-1.5 transition-colors ${
                      isInStock
                        ? 'bg-[#FF3B30]/10 text-[#FF3B30] hover:bg-[#FF3B30]/20'
                        : 'bg-[#34C759]/10 text-[#34C759] hover:bg-[#34C759]/20'
                    }`}
                    data-testid={`toggle-stock-${product.id}`}
                  >
                    {isInStock ? 'Mark Out of Stock' : 'Mark In Stock'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
