import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Package, Search, RefreshCw, DollarSign, Tag, Pencil, AlertTriangle, TrendingDown, Calendar, Hash, Shield } from 'lucide-react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { individualProducts, bulkOnlyProducts } from '../../data/products';

const staticProducts = [
  ...individualProducts.map(p => ({ ...p, type: 'Individual + Bulk' })),
  ...bulkOnlyProducts.map(p => ({ ...p, type: 'Bulk Only' })),
];

export default function AdminInventoryPage() {
  const { token } = useAdminAuth();
  const [allProducts, setAllProducts] = useState(staticProducts);
  const [stock, setStock] = useState({});
  const [lowStockMap, setLowStockMap] = useState({});
  const [quantities, setQuantities] = useState({});
  const [restockDates, setRestockDates] = useState({});
  const [variantStock, setVariantStock] = useState({});
  const [projections, setProjections] = useState({});
  const [pricing, setPricing] = useState({});
  const [floorPrices, setFloorPrices] = useState({});
  const [editingId, setEditingId] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [saveMsg, setSaveMsg] = useState('');
  const [showAlerts, setShowAlerts] = useState(false);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    const [stockRes, pricingRes, projRes, floorRes, prodRes] = await Promise.all([
      fetch(`${API}/api/admin/stock`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/pricing`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/inventory/projections`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/price-match/floors`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/products`, { headers }).then(r => r.json()),
    ]);
    setStock(stockRes.stock || {});
    setLowStockMap(stockRes.lowStock || {});
    setQuantities(stockRes.quantities || {});
    setRestockDates(stockRes.restockDates || {});
    setVariantStock(stockRes.variantStock || {});
    setPricing(pricingRes.pricing || {});
    setProjections(projRes.projections || {});
    setFloorPrices(floorRes.floors || {});
    // Merge static + custom products
    const customProducts = (prodRes.products || []).map(p => ({
      ...p,
      type: p.purchaseType === 'bulk' ? 'Bulk Only' : 'Individual + Bulk',
    }));
    const staticIds = new Set(staticProducts.map(p => p.id));
    const merged = [...staticProducts, ...customProducts.filter(p => !staticIds.has(p.id))];
    setAllProducts(merged);
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [token]);

  const toggleStock = async (productId, currentlyInStock) => {
    const newVal = !currentlyInStock;
    setStock(prev => ({ ...prev, [productId]: newVal }));
    if (newVal) {
      setLowStockMap(prev => ({ ...prev, [productId]: false }));
      // When toggling fully in stock, set both variants in stock
      setVariantStock(prev => ({ ...prev, [productId]: { individualInStock: true, bulkInStock: true } }));
      await fetch(`${API}/api/admin/stock/${productId}`, {
        method: 'POST', headers,
        body: JSON.stringify({ inStock: true, lowStock: false, individualInStock: true, bulkInStock: true }),
      });
    } else {
      // When toggling fully out of stock, set both variants out
      setVariantStock(prev => ({ ...prev, [productId]: { individualInStock: false, bulkInStock: false } }));
      await fetch(`${API}/api/admin/stock/${productId}`, {
        method: 'POST', headers,
        body: JSON.stringify({ inStock: false, lowStock: false, individualInStock: false, bulkInStock: false }),
      });
    }
  };

  const toggleVariantStock = async (productId, variant) => {
    const current = variantStock[productId] || { individualInStock: stock[productId] !== false, bulkInStock: stock[productId] !== false };
    const newVariant = { ...current, [variant]: !current[variant] };
    const anyInStock = newVariant.individualInStock || newVariant.bulkInStock;
    setVariantStock(prev => ({ ...prev, [productId]: newVariant }));
    setStock(prev => ({ ...prev, [productId]: anyInStock }));
    if (!anyInStock) setLowStockMap(prev => ({ ...prev, [productId]: false }));
    await fetch(`${API}/api/admin/stock/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({
        inStock: anyInStock,
        lowStock: anyInStock ? lowStockMap[productId] || false : false,
        individualInStock: newVariant.individualInStock,
        bulkInStock: newVariant.bulkInStock,
      }),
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

  const saveQuantity = async (productId) => {
    const qty = editForm.quantity ?? quantities[productId] ?? 0;
    const restock = editForm.restockDate ?? restockDates[productId] ?? '';
    await fetch(`${API}/api/admin/stock/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({
        inStock: stock[productId] !== false,
        lowStock: lowStockMap[productId] || false,
        quantity: parseInt(qty) || 0,
        restockDate: restock || null,
      }),
    });
    setQuantities(prev => ({ ...prev, [productId]: parseInt(qty) || 0 }));
    if (restock) setRestockDates(prev => ({ ...prev, [productId]: restock }));
    setSaveMsg(`${productId} inventory saved`);
    setTimeout(() => setSaveMsg(''), 2000);
  };

  const startEdit = (product) => {
    const override = pricing[product.id] || {};
    setEditingId(product.id);
    setEditForm({
      singlePrice: override.singlePrice ?? product.singlePrice ?? null,
      bulkPrice: override.bulkPrice ?? product.bulkPrice ?? null,
      onSale: override.onSale || false,
      displayName: override.displayName || product.name,
      trialDataUrl: override.trialDataUrl || '',
      quantity: quantities[product.id] ?? 0,
      restockDate: restockDates[product.id] || '',
      floorPriceSingle: floorPrices[product.id]?.floorPriceSingle ?? '',
      floorPriceBulk: floorPrices[product.id]?.floorPriceBulk ?? '',
    });
    setSaveMsg('');
  };

  const savePrice = async (productId) => {
    // Save pricing
    await fetch(`${API}/api/admin/pricing/${productId}`, {
      method: 'POST', headers,
      body: JSON.stringify({
        singlePrice: editForm.singlePrice,
        bulkPrice: editForm.bulkPrice,
        onSale: editForm.onSale,
        displayName: editForm.displayName,
        trialDataUrl: editForm.trialDataUrl,
      }),
    });
    // Save inventory
    await saveQuantity(productId);
    // Save floor prices
    const hasFloorSingle = editForm.floorPriceSingle !== '' && editForm.floorPriceSingle !== undefined;
    const hasFloorBulk = editForm.floorPriceBulk !== '' && editForm.floorPriceBulk !== undefined;
    if (hasFloorSingle || hasFloorBulk) {
      await fetch(`${API}/api/admin/price-match/floors/${productId}`, {
        method: 'POST', headers,
        body: JSON.stringify({ floorPriceSingle: parseFloat(editForm.floorPriceSingle) || 0, floorPriceBulk: parseFloat(editForm.floorPriceBulk) || 0 }),
      });
      setFloorPrices(prev => ({ ...prev, [productId]: { floorPriceSingle: parseFloat(editForm.floorPriceSingle) || 0, floorPriceBulk: parseFloat(editForm.floorPriceBulk) || 0 } }));
    }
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
  const reorderAlerts = allProducts.filter(p => {
    const proj = projections[p.id];
    return proj && proj.needsReorder;
  });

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
          {reorderAlerts.length > 0 && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowAlerts(!showAlerts)}
              className={`rounded-none text-xs ${showAlerts ? 'border-[#FF3B30] text-[#FF3B30]' : 'border-[#FF9500] text-[#FF9500]'}`}
              data-testid="reorder-alerts-btn"
            >
              <AlertTriangle className="w-3 h-3 mr-1" /> {reorderAlerts.length} Reorder Alert{reorderAlerts.length > 1 ? 's' : ''}
            </Button>
          )}
          <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Reorder Alerts Panel */}
      {showAlerts && reorderAlerts.length > 0 && (
        <div className="bg-[#FF3B30]/5 border border-[#FF3B30]/20 p-4 mb-6 space-y-2" data-testid="reorder-alerts-panel">
          <h3 className="text-sm font-bold text-[#FF3B30] flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" /> Reorder Alerts — Low Projected Supply
          </h3>
          {reorderAlerts.map(p => {
            const proj = projections[p.id] || {};
            return (
              <div key={p.id} className="flex items-center justify-between bg-[#0A0A0A] p-3 border border-[#FF3B30]/10">
                <div>
                  <p className="text-sm font-semibold text-white">{getDisplayName(p)} <span className="text-[#52525B] text-xs">({p.dosage})</span></p>
                  <p className="text-xs text-[#A1A1AA]">
                    {proj.quantity || 0} units remaining | {proj.avgDaily || 0}/day avg | 
                    <span className="text-[#FF3B30] font-bold"> {proj.daysOfSupply ?? '?'} days supply</span>
                  </p>
                </div>
                <TrendingDown className="w-5 h-5 text-[#FF3B30]" />
              </div>
            );
          })}
        </div>
      )}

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
            <div className="col-span-1">Qty</div>
            <div className="col-span-1">Supply</div>
            <div className="col-span-2">Single / Bulk</div>
            <div className="col-span-1 text-center">Sale</div>
            <div className="col-span-1">Stock</div>
            <div className="col-span-3">Actions</div>
          </div>

          {filtered.map(product => {
            const isInStock = stock[product.id] !== false;
            const isLow = lowStockMap[product.id] || false;
            const dp = getDisplayPrice(product);
            const dName = getDisplayName(product);
            const isEditing = editingId === product.id;
            const qty = quantities[product.id] ?? 0;
            const proj = projections[product.id] || {};
            const singleChanged = dp.single !== product.singlePrice && dp.single !== null;
            const bulkChanged = dp.bulk !== product.bulkPrice && dp.bulk !== null;
            const singleDown = singleChanged && dp.single < product.singlePrice;
            const bulkDown = bulkChanged && dp.bulk < product.bulkPrice;

            return (
              <div key={product.id}>
                <div
                  className={`grid grid-cols-12 gap-3 px-4 py-3 items-center border border-white/5 ${
                    proj.needsReorder ? 'bg-[#FF3B30]/5 border-[#FF3B30]/20' : dp.onSale ? 'bg-[#FFD700]/5 border-[#FFD700]/20' : !isInStock ? 'bg-[#FF3B30]/5' : isLow ? 'bg-[#FF9500]/5 border-[#FF9500]/20' : 'bg-[#0A0A0A]'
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
                        {proj.needsReorder && <span className="text-[10px] font-bold text-[#FF3B30] bg-[#FF3B30]/20 px-1.5 py-0.5">REORDER</span>}
                      </p>
                      <p className="text-xs text-[#52525B]">{product.dosage} | {product.type === 'Bulk Only' ? 'Bulk' : 'Both'}</p>
                    </div>
                  </div>
                  <div className="col-span-1">
                    <span className={`text-sm font-bold ${qty === 0 ? 'text-[#FF3B30]' : qty < 20 ? 'text-[#FF9500]' : 'text-white'}`}>
                      {qty}
                    </span>
                  </div>
                  <div className="col-span-1">
                    {proj.daysOfSupply != null ? (
                      <span className={`text-xs font-bold ${proj.daysOfSupply < 7 ? 'text-[#FF3B30]' : proj.daysOfSupply < 14 ? 'text-[#FF9500]' : 'text-[#34C759]'}`}>
                        {proj.daysOfSupply}d
                      </span>
                    ) : (
                      <span className="text-xs text-[#52525B]">—</span>
                    )}
                  </div>
                  <div className="col-span-2 text-xs">
                    <span className="text-white">{dp.single != null ? `$${dp.single}` : '—'}</span>
                    <span className="text-[#52525B]"> / </span>
                    <span className="text-white">{dp.bulk != null ? `$${dp.bulk}` : '—'}</span>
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
                      {isInStock ? 'ALL IN' : 'ALL OUT'}
                    </button>
                    {(() => {
                      const vs = variantStock[product.id] || {};
                      const indIn = vs.individualInStock !== undefined ? vs.individualInStock : isInStock;
                      const bulkIn = vs.bulkInStock !== undefined ? vs.bulkInStock : isInStock;
                      return (
                        <>
                          {product.type === 'Individual + Bulk' && (
                            <button
                              onClick={() => toggleVariantStock(product.id, 'individualInStock')}
                              className={`text-[9px] font-bold px-1.5 py-0.5 ${indIn ? 'bg-[#007AFF]/20 text-[#007AFF]' : 'bg-[#FF3B30]/10 text-[#FF3B30]'}`}
                              data-testid={`toggle-ind-stock-${product.id}`}
                            >
                              Ind: {indIn ? 'IN' : 'OUT'}
                            </button>
                          )}
                          <button
                            onClick={() => toggleVariantStock(product.id, 'bulkInStock')}
                            className={`text-[9px] font-bold px-1.5 py-0.5 ${bulkIn ? 'bg-[#5856D6]/20 text-[#5856D6]' : 'bg-[#FF3B30]/10 text-[#FF3B30]'}`}
                            data-testid={`toggle-bulk-stock-${product.id}`}
                          >
                            Bulk: {bulkIn ? 'IN' : 'OUT'}
                          </button>
                        </>
                      );
                    })()}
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
                  <div className="col-span-3 flex gap-1">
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
                    {/* Inventory */}
                    <div className="grid grid-cols-12 gap-3 items-center">
                      <div className="col-span-2">
                        <label className="text-[10px] text-[#52525B] uppercase tracking-wider block mb-1">
                          <Hash className="w-3 h-3 inline mr-1" />Quantity
                        </label>
                        <Input
                          type="number"
                          value={editForm.quantity ?? ''}
                          onChange={e => setEditForm(f => ({ ...f, quantity: e.target.value }))}
                          className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                          placeholder="0"
                          data-testid={`input-qty-${product.id}`}
                        />
                      </div>
                      <div className="col-span-3">
                        <label className="text-[10px] text-[#52525B] uppercase tracking-wider block mb-1">
                          <Calendar className="w-3 h-3 inline mr-1" />Restock Date
                        </label>
                        <Input
                          type="date"
                          value={editForm.restockDate || ''}
                          onChange={e => setEditForm(f => ({ ...f, restockDate: e.target.value }))}
                          className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                          data-testid={`input-restock-${product.id}`}
                        />
                      </div>
                      <div className="col-span-2">
                        {product.singlePrice != null && (
                          <>
                            <label className="text-[10px] text-[#52525B] uppercase tracking-wider block mb-1">Single $</label>
                            <Input
                              type="number" step="1"
                              value={editForm.singlePrice ?? ''}
                              onChange={e => setEditForm(f => ({ ...f, singlePrice: parseFloat(e.target.value) || null }))}
                              className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                              data-testid={`input-single-${product.id}`}
                            />
                          </>
                        )}
                      </div>
                      <div className="col-span-2">
                        {product.bulkPrice != null && (
                          <>
                            <label className="text-[10px] text-[#52525B] uppercase tracking-wider block mb-1">Bulk $</label>
                            <Input
                              type="number" step="1"
                              value={editForm.bulkPrice ?? ''}
                              onChange={e => setEditForm(f => ({ ...f, bulkPrice: parseFloat(e.target.value) || null }))}
                              className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs"
                              data-testid={`input-bulk-${product.id}`}
                            />
                          </>
                        )}
                      </div>
                      <div className="col-span-1 text-center pt-4">
                        <label className="flex items-center justify-center gap-1 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={editForm.onSale}
                            onChange={e => setEditForm(f => ({ ...f, onSale: e.target.checked }))}
                            className="w-4 h-4 accent-[#FFD700]"
                            data-testid={`sale-toggle-${product.id}`}
                          />
                          <span className="text-[9px] text-[#52525B]">Sale</span>
                        </label>
                      </div>
                      <div className="col-span-2 pt-4">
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
                    {/* Trial Data URL */}
                    <div className="flex items-center gap-3">
                      <label className="text-[10px] text-[#52525B] uppercase tracking-wider w-24 flex-shrink-0">Trial Data URL</label>
                      <Input
                        value={editForm.trialDataUrl || ''}
                        onChange={e => setEditForm(f => ({ ...f, trialDataUrl: e.target.value }))}
                        className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs flex-1"
                        placeholder={`https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(product.name)}`}
                        data-testid={`input-trial-${product.id}`}
                      />
                    </div>
                    {!editForm.trialDataUrl && (
                      <p className="text-[10px] text-[#52525B] ml-[108px]">
                        Suggested: <button
                          className="text-[#FF3B30] hover:underline"
                          onClick={() => setEditForm(f => ({ ...f, trialDataUrl: `https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(product.name)}` }))}
                        >
                          PubMed search for {product.name}
                        </button>
                      </p>
                    )}
                    {/* Floor Prices for Price Match */}
                    <div className="flex items-center gap-3 flex-wrap">
                      <label className="text-[10px] text-[#FFD700] uppercase tracking-wider w-24 flex-shrink-0 flex items-center gap-1">
                        <Shield className="w-3 h-3" /> Floor Single
                      </label>
                      <Input
                        type="number" step="1"
                        value={editForm.floorPriceSingle ?? ''}
                        onChange={e => setEditForm(f => ({ ...f, floorPriceSingle: e.target.value }))}
                        className="bg-[#0A0A0A] border-[#FFD700]/20 h-7 rounded-none text-white text-xs w-28"
                        placeholder="Min $ single"
                        data-testid={`input-floor-single-${product.id}`}
                      />
                      {product.bulkPrice && (
                        <>
                          <label className="text-[10px] text-[#FFD700] uppercase tracking-wider flex-shrink-0 flex items-center gap-1">
                            <Shield className="w-3 h-3" /> Floor Bulk
                          </label>
                          <Input
                            type="number" step="1"
                            value={editForm.floorPriceBulk ?? ''}
                            onChange={e => setEditForm(f => ({ ...f, floorPriceBulk: e.target.value }))}
                            className="bg-[#0A0A0A] border-[#FFD700]/20 h-7 rounded-none text-white text-xs w-28"
                            placeholder="Min $ bulk"
                            data-testid={`input-floor-bulk-${product.id}`}
                          />
                        </>
                      )}
                      <span className="text-[10px] text-[#52525B]">Min price for Price Match</span>
                    </div>
                    {/* Projection Info */}
                    {proj.avgDaily > 0 && (
                      <div className="flex items-center gap-4 ml-[108px] text-[10px] text-[#A1A1AA]">
                        <span>Sold 30d: <strong className="text-white">{proj.sold30d}</strong></span>
                        <span>Avg/day: <strong className="text-white">{proj.avgDaily}</strong></span>
                        <span>Days supply: <strong className={proj.daysOfSupply < 14 ? 'text-[#FF3B30]' : 'text-[#34C759]'}>{proj.daysOfSupply}</strong></span>
                      </div>
                    )}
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
