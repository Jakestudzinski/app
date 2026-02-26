import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Tag, Plus, Trash2, Percent, DollarSign, TrendingUp, ShoppingBag, RefreshCw } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from '../../components/ui/select';

export default function AdminPromoCodesPage() {
  const { token } = useAdminAuth();
  const [codes, setCodes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ code: '', discountType: 'percentage', discountValue: '', minOrder: '', maxUses: '' });
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchCodes = () => {
    setLoading(true);
    fetch(`${API}/api/admin/promo-codes`, { headers })
      .then(r => r.json())
      .then(d => setCodes(d.codes || []))
      .finally(() => setLoading(false));
  };

  useEffect(() => { fetchCodes(); }, [token]);

  const createCode = async () => {
    if (!form.code || !form.discountValue) return;
    const res = await fetch(`${API}/api/admin/promo-codes`, {
      method: 'POST', headers,
      body: JSON.stringify({
        code: form.code,
        discountType: form.discountType,
        discountValue: parseFloat(form.discountValue),
        minOrder: parseFloat(form.minOrder) || 0,
        maxUses: parseInt(form.maxUses) || 0,
      }),
    });
    if (res.ok) {
      setForm({ code: '', discountType: 'percentage', discountValue: '', minOrder: '', maxUses: '' });
      setShowForm(false);
      fetchCodes();
    } else {
      const data = await res.json();
      alert(data.detail || 'Error creating code');
    }
  };

  const deactivate = async (id) => {
    await fetch(`${API}/api/admin/promo-codes/${id}`, { method: 'DELETE', headers });
    fetchCodes();
  };

  const totalSales = codes.reduce((s, c) => s + (c.salesCount || 0), 0);
  const totalRevenue = codes.reduce((s, c) => s + (c.totalRevenue || 0), 0);
  const totalDiscounts = codes.reduce((s, c) => s + (c.totalDiscountGiven || 0), 0);

  return (
    <div data-testid="admin-promo-codes-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Promo Codes</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">{codes.length} codes | {totalSales} total sales | ${totalRevenue.toLocaleString()} revenue</p>
        </div>
        <div className="flex gap-2">
          <Button variant="ghost" size="sm" onClick={fetchCodes} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
          <Button onClick={() => setShowForm(!showForm)} className="bg-[#FF3B30] hover:bg-[#D62F24] rounded-none" data-testid="new-promo-btn">
            <Plus className="w-4 h-4 mr-1" /> New Code
          </Button>
        </div>
      </div>

      {/* Summary stats */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-2 mb-1">
            <ShoppingBag className="w-4 h-4 text-[#FF3B30]" />
            <p className="text-xs text-[#A1A1AA] uppercase tracking-wider">Total Promo Sales</p>
          </div>
          <p className="text-3xl font-bold text-white">{totalSales}</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-2 mb-1">
            <TrendingUp className="w-4 h-4 text-[#34C759]" />
            <p className="text-xs text-[#A1A1AA] uppercase tracking-wider">Revenue from Promos</p>
          </div>
          <p className="text-3xl font-bold text-[#34C759]">${totalRevenue.toLocaleString()}</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-2 mb-1">
            <DollarSign className="w-4 h-4 text-[#FF9500]" />
            <p className="text-xs text-[#A1A1AA] uppercase tracking-wider">Discounts Given</p>
          </div>
          <p className="text-3xl font-bold text-[#FF9500]">${totalDiscounts.toLocaleString()}</p>
        </div>
      </div>

      {/* Create form */}
      {showForm && (
        <div className="bg-[#0A0A0A] border border-white/10 p-4 mb-6 space-y-3" data-testid="promo-form">
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            <Input
              placeholder="CODE"
              value={form.code}
              onChange={e => setForm(p => ({ ...p, code: e.target.value.toUpperCase() }))}
              className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white uppercase"
              data-testid="promo-code-input"
            />
            <Select value={form.discountType} onValueChange={v => setForm(p => ({ ...p, discountType: v }))}>
              <SelectTrigger className="bg-[#1C1C1E] border-white/10 rounded-none h-9" data-testid="promo-type-select">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-[#1C1C1E] border-white/10 rounded-none">
                <SelectItem value="percentage">Percentage</SelectItem>
                <SelectItem value="fixed">Fixed Amount</SelectItem>
              </SelectContent>
            </Select>
            <Input
              placeholder="Value"
              type="number"
              value={form.discountValue}
              onChange={e => setForm(p => ({ ...p, discountValue: e.target.value }))}
              className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white"
              data-testid="promo-value-input"
            />
            <Input
              placeholder="Min order $"
              type="number"
              value={form.minOrder}
              onChange={e => setForm(p => ({ ...p, minOrder: e.target.value }))}
              className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white"
            />
            <Input
              placeholder="Max uses (0=unlimited)"
              type="number"
              value={form.maxUses}
              onChange={e => setForm(p => ({ ...p, maxUses: e.target.value }))}
              className="bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white"
            />
          </div>
          <Button onClick={createCode} size="sm" className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none" data-testid="create-promo-btn">
            Create Code
          </Button>
        </div>
      )}

      {/* Code cards */}
      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : codes.length === 0 ? (
        <p className="text-[#A1A1AA]">No promo codes created yet.</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {codes.map(c => (
            <div key={c.id} className="bg-[#0A0A0A] border border-white/10 p-5 hover:border-[#FF3B30]/30 transition-colors" data-testid={`promo-card-${c.code}`}>
              {/* Header: Code name + status */}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <Tag className="w-5 h-5 text-[#FF3B30]" />
                  <span className="text-xl font-black text-white font-mono tracking-wider">{c.code}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`text-[10px] font-bold uppercase px-2 py-0.5 ${c.isActive ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF3B30]/20 text-[#FF3B30]'}`}>
                    {c.isActive ? 'Active' : 'Inactive'}
                  </span>
                  {c.isActive && (
                    <button onClick={() => deactivate(c.id)} className="text-[#52525B] hover:text-[#FF3B30] p-1" data-testid={`deactivate-promo-${c.code}`}>
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>

              {/* Discount info */}
              <div className="flex items-center gap-2 mb-4">
                <span className="bg-[#FF3B30]/15 text-[#FF3B30] px-3 py-1 text-lg font-bold">
                  {c.discountType === 'percentage' ? `${c.discountValue}% OFF` : `$${c.discountValue} OFF`}
                </span>
                {c.minOrder > 0 && <span className="text-xs text-[#52525B]">min ${c.minOrder}</span>}
                <span className="text-xs text-[#52525B]">Used: {c.usedCount || 0}{c.maxUses > 0 ? `/${c.maxUses}` : ''}</span>
              </div>

              {/* Sales stats - BOLD */}
              <div className="grid grid-cols-3 gap-3 bg-[#111] p-3">
                <div>
                  <p className="text-2xl font-bold text-white">{c.salesCount || 0}</p>
                  <p className="text-[10px] text-[#52525B] uppercase">Sales</p>
                </div>
                <div>
                  <p className="text-2xl font-bold text-[#34C759]">${(c.totalRevenue || 0).toLocaleString()}</p>
                  <p className="text-[10px] text-[#52525B] uppercase">Revenue</p>
                </div>
                <div>
                  <p className="text-2xl font-bold text-[#FF9500]">${(c.totalDiscountGiven || 0).toLocaleString()}</p>
                  <p className="text-[10px] text-[#52525B] uppercase">Discounts</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
