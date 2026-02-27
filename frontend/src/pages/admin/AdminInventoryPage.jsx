import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Package, Search, RefreshCw, DollarSign, Tag, Pencil, AlertTriangle } from 'lucide-react';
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
  const [lowStockMap, setLowStockMap] = useState({});
  const [pricing, setPricing] = useState({});
  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [saveMsg, setSaveMsg] = useState('');
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    const [stockRes, pricingRes] = await Promise.all([
      fetch(`${API}/api/admin/stock`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/pricing`, { headers }).then(r => r.json()),
    ]);
    setStock(stockRes.stock || {});
    setLowStockMap(stockRes.lowStock || {});
    setPricing(pricingRes.pricing || {});
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [token]);

  const toggleStock = async (productId, currentlyInStock) => {
    const newVal = !currentlyInStock;
    setStock(prev => ({ ...prev, [productId]: newVal }));
    if (newVal) setLowStockMap(prev => ({ ...prev, [productId]: false }));
    await fetch(`${API}/api/admin/stock/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({ inStock: newVal, lowStock: newVal ? lowStockMap[productId] || false : false }),
    });
  };

  const toggleLowStock = async (productId) => {
    const newVal = !lowStockMap[productId];
    setLowStockMap(prev => ({ ...prev, [productId]: newVal }));
    await fetch(`${API}/api/admin/stock/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({ inStock: stock[productId] !== false, lowStock: newVal }),
    });
  };

  const startEdit = (product) => {
    const override = pricing[product.id] || {};
    setEditingId(product.id);
    setEditForm({
      singlePrice: override.singlePrice ?? product.singlePrice ?? null,
      bulkPrice: override.bulkPrice ?? product.bulkPrice ?? null,
      onSale: override.onSale || false,
      displayName: override.displayName || product.name,
    });
    setSaveMsg('');
  };

  const savePrice = async (productId) => {
    await fetch(`${API}/api/admin/pricing/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify(editForm),
    });
    setPricing(prev => ({ ...prev, [productId]: { ...editForm, productId } }));
    setEditingId(null);
    setSaveMsg(`${productId} saved`);
    setTimeout(() => setSaveMsg(''), 2000);
  };

  const getDisplayPrice = (product) => {
    const override = pricing[product.id];
    return {
      single: override?.singlePrice ?? product.singlePrice,
      bulk: override?.bulkPrice ?? product.bulkPrice,
      onSale: override?.onSale || false,
    };
  };

  const getDisplayName = (product) => pricing[product.id]?.displayName || product.name;

  const filtered = allProducts.filter(p =>
    !search || p.name.toLowerCase().includes(search.toLowerCase()) ||
    getDisplayName(p).toLowerCase().includes(search.toLowerCase()) ||
    p.dosage.toLowerCase().includes(search.toLowerCase()) ||
    p.id.toLowerCase().includes(search.toLowerCase())
  );

  const inStockCount = allProducts.filter(p => stock[p.id] !== false).length;
  const outOfStockCount = allProducts.length - inStockCount;
  const onSaleCount = allProducts.filter(p => pricing[p.id]?.onSale).length;
  const lowStockCount = allProducts.filter(p => lowStockMap[p.id]).length;

  return (
    <div data-testid="admin-inventory-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Inventory & Pricing</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            <span className="text-[#34C759]">{inStockCount} in stock</span>
            {lowStockCount > 0 && <span className="text-[#FF9500]"> | {lowStockCount} low stock</span>}
            {outOfStockCount > 0 && <span className="text-[#FF3B30]"> | {outOfStockCount} out of stock</span>}
            {onSaleCount > 0 && <span className="text-[#FFD700]"> | {onSaleCount} on sale</span>}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {saveMsg && <span className="text-xs text-[#34C759]">{saveMsg}</span>}
          <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>
      </div>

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
          <div className="grid grid-cols-12 gap-3 px-4 py-2 text-[10px] text-[#52525B] uppercase tracking-wider">
            <div className="col-span-3">Product</div>
            <div className="col-span-1">Type</div>
            <div className="col-span-2">Single</div>
            <div className="col-span-2">Bulk</div>
            <div className="col-span-1 text-center">Sale</div>
            <div className="col-span-1">Stock</div>
            <div className="col-span-2">Actions</div>
          </div>

          {filtered.map(product => {
            const isInStock = stock[product.id] !== false;
            const isLow = lowStockMap[product.id] || false;
            const dp = getDisplayPrice(product);
            const dName = getDisplayName(product);
            const isEditing = editingId === product.id;
            const singleChanged = dp.single !== product.singlePrice && dp.single !== null;
            const bulkChanged = dp.bulk !== product.bulkPrice && dp.bulk !== null;
            const singleDown = singleChanged && dp.single < product.singlePrice;
            const bulkDown = bulkChanged && dp.bulk < product.bulkPrice;

            return (
              <div key={product.id}>
                <div
                  className={`grid grid-cols-12 gap-3 px-4 py-3 items-center border border-white/5 ${
                    dp.onSale ? 'bg-[#FFD700]/5 border-[#FFD700]/20' : !isInStock ? 'bg-[#FF3B30]/5' : isLow ? 'bg-[#FF9500]/5 border-[#FF9500]/20' : 'bg-[#0A0A0A]'
                  }`}
                  data-testid={`inventory-row-${product.id}`}
                >
                  <div className="col-span-3 flex items-center gap-3">
                    <Package className={`w-4 h-4 flex-shrink-0 ${dp.onSale ? 'text-[#FFD700]' : isInStock ? (isLow ? 'text-[#FF9500]' : 'text-[#34C759]') : 'text-[#FF3B30]'}`} />
                    <div>
                      <p className="text-sm font-semibold text-white flex items-center gap-2">
                        {dName !== product.name ? (
                          <span>{dName} <span className="text-[9px] text-[#52525B]">({product.name})</span></span>
                        ) : product.name}
                        {dp.onSale && <span className="text-[10px] font-bold text-[#FFD700] bg-[#FFD700]/20 px-1.5 py-0.5">SALE</span>}
                        {isLow && isInStock && <span className="text-[10px] font-bold text-[#FF9500] bg-[#FF9500]/20 px-1.5 py-0.5">LOW</span>}
                      </p>
                      <p className="text-xs text-[#52525B]">{product.dosage}</p>
                    </div>
                  </div>
                  <div className="col-span-1">
                    <span className={`text-[10px] px-1.5 py-0.5 ${product.type === 'Bulk Only' ? 'bg-[#FF6B00]/20 text-[#FF6B00]' : 'bg-white/5 text-[#52525B]'}`}>
                      {product.type === 'Bulk Only' ? 'Bulk' : 'Both'}
                    </span>
                  </div>
                  <div className="col-span-2 text-sm">
                    {product.singlePrice ? (
                      <div>
                        {singleChanged ? (
                          <>
                            <span className="text-[#52525B] line-through text-xs">${product.singlePrice}</span>
                            <span className={`ml-1 font-bold ${singleDown ? 'text-[#34C759]' : 'text-[#FF9500]'}`}>${dp.single}</span>
                            {singleDown && <span className="ml-1 text-[10px] text-[#34C759]">-{Math.round((1 - dp.single / product.singlePrice) * 100)}%</span>}
                          </>
                        ) : (
                          <span className="text-white">${dp.single}</span>
                        )}
                      </div>
                    ) : <span className="text-[#52525B]">—</span>}
                  </div>
                  <div className="col-span-2 text-sm">
                    {product.bulkPrice ? (
                      <div>
                        {bulkChanged ? (
                          <>
                            <span className="text-[#52525B] line-through text-xs">${product.bulkPrice}</span>
                            <span className={`ml-1 font-bold ${bulkDown ? 'text-[#34C759]' : 'text-[#FF9500]'}`}>${dp.bulk}</span>
                            {bulkDown && <span className="ml-1 text-[10px] text-[#34C759]">-{Math.round((1 - dp.bulk / product.bulkPrice) * 100)}%</span>}
                          </>
                        ) : (
                          <span className="text-white">${dp.bulk}/{product.bulkQty}</span>
                        )}
                      </div>
                    ) : <span className="text-[#52525B]">—</span>}
                  </div>
                  <div className="col-span-1 text-center">
                    {dp.onSale ? (
                      <Tag className="w-4 h-4 text-[#FFD700] mx-auto" />
                    ) : <span className="text-[#52525B]">—</span>}
                  </div>
                  <div className="col-span-1 flex flex-col gap-1">
                    <button
                      onClick={() => toggleStock(product.id, isInStock)}
                      className={`text-[10px] font-bold px-2 py-1 ${isInStock ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF3B30]/20 text-[#FF3B30]'}`}
                      data-testid={`toggle-stock-${product.id}`}
                    >
                      {isInStock ? 'IN' : 'OUT'}
                    </button>
                    {isInStock && (
                      <button
                        onClick={() => toggleLowStock(product.id)}
                        className={`text-[9px] font-bold px-1.5 py-0.5 ${isLow ? 'bg-[#FF9500]/20 text-[#FF9500]' : 'bg-white/5 text-[#52525B]'}`}
                        data-testid={`toggle-low-stock-${product.id}`}
                      >
                        {isLow ? 'LOW' : '+ Low'}
                      </button>
                    )}
                  </div>
                  <div className="col-span-2 flex gap-1">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => isEditing ? setEditingId(null) : startEdit(product)}
                      className="border-white/10 text-[#A1A1AA] rounded-none h-7 text-[10px] px-2"
                      data-testid={`edit-price-${product.id}`}
                    >
                      <Pencil className="w-3 h-3 mr-1" /> {isEditing ? 'Cancel' : 'Edit'}
                    </Button>
                  </div>
                </div>

                {/* Edit Row */}
                {isEditing && (
                  <div className="bg-[#111] border border-white/10 border-t-0 px-4 py-3 space-y-3" data-testid={`edit-form-${product.id}`}>
                    {/* Display Name */}
                    <div className="flex items-center gap-3">
                      <label className="text-[10px] text-[#52525B] uppercase tracking-wider w-24 flex-shrink-0">Display Name</label>
                      <Input
                        value={editForm.displayName || ''}
                        onChange={e => setEditForm(f => ({ ...f, displayName: e.target.value }))}
                        className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs flex-1"
                        placeholder={product.name}
                        data-testid={`input-name-${product.id}`}
                      />
                    </div>
                    {/* Pricing */}
                    <div className="grid grid-cols-12 gap-3 items-center">
                      <div className="col-span-3 text-xs text-[#A1A1AA]">
                        Base: ${product.singlePrice || '—'} / ${product.bulkPrice || '—'}
                      </div>
                      <div className="col-span-1"></div>
                      <div className="col-span-2">
                        {product.singlePrice != null && (
                          <Input
                            type="number"
                            step="1"
                            value={editForm.singlePrice ?? ''}
                            onChange={e => setEditForm(f => ({ ...f, singlePrice: parseFloat(e.target.value) || null }))}
                            className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                            placeholder="Single $"
                            data-testid={`input-single-${product.id}`}
                          />
                        )}
                      </div>
                      <div className="col-span-2">
                        {product.bulkPrice != null && (
                          <Input
                            type="number"
                            step="1"
                            value={editForm.bulkPrice ?? ''}
                            onChange={e => setEditForm(f => ({ ...f, bulkPrice: parseFloat(e.target.value) || null }))}
                            className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                            placeholder="Bulk $"
                            data-testid={`input-bulk-${product.id}`}
                          />
                        )}
                      </div>
                      <div className="col-span-1 text-center">
                        <label className="flex items-center justify-center gap-1 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={editForm.onSale}
                            onChange={e => setEditForm(f => ({ ...f, onSale: e.target.checked }))}
                            className="w-4 h-4 accent-[#FFD700]"
                            data-testid={`sale-toggle-${product.id}`}
                          />
                        </label>
                      </div>
                      <div className="col-span-1"></div>
                      <div className="col-span-2">
                        <Button
                          size="sm"
                          onClick={() => savePrice(product.id)}
                          className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-7 text-[10px] w-full"
                          data-testid={`save-price-${product.id}`}
                        >
                          Save
                        </Button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
