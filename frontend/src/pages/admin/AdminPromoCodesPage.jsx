import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Tag, Plus, Trash2, Edit2, Check, X, DollarSign, Percent } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

export default function AdminPromoCodesPage() {
  const { token } = useAdminAuth();
  const [codes, setCodes] = useState([]);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ code: '', discountType: 'percentage', discountValue: '', minOrder: '', maxUses: '', expiresAt: '' });
  const [editId, setEditId] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [msg, setMsg] = useState('');

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const loadCodes = () => {
    fetch(`${API}/api/admin/promo-codes`, { headers }).then(r => r.json()).then(d => setCodes(d.codes || []));
  };
  useEffect(loadCodes, []);

  const createCode = async () => {
    const res = await fetch(`${API}/api/admin/promo-codes`, {
      method: 'POST', headers,
      body: JSON.stringify({
        code: form.code,
        discountType: form.discountType,
        discountValue: parseFloat(form.discountValue) || 0,
        minOrder: parseFloat(form.minOrder) || 0,
        maxUses: parseInt(form.maxUses) || 0,
        expiresAt: form.expiresAt || null,
      }),
    });
    if (res.ok) {
      setShowCreate(false);
      setForm({ code: '', discountType: 'percentage', discountValue: '', minOrder: '', maxUses: '', expiresAt: '' });
      loadCodes();
    } else {
      const err = await res.json();
      setMsg(err.detail || 'Error creating code');
    }
  };

  const deleteCode = async (id) => {
    await fetch(`${API}/api/admin/promo-codes/${id}`, { method: 'DELETE', headers });
    loadCodes();
  };

  const startEdit = (code) => {
    setEditId(code.id);
    setEditForm({
      discountType: code.discountType,
      discountValue: code.discountValue,
      minOrder: code.minOrder || 0,
      maxUses: code.maxUses || 0,
    });
  };

  const saveEdit = async (id) => {
    await fetch(`${API}/api/admin/promo-codes/${id}`, {
      method: 'PUT', headers,
      body: JSON.stringify({
        discountType: editForm.discountType,
        discountValue: parseFloat(editForm.discountValue) || 0,
        minOrder: parseFloat(editForm.minOrder) || 0,
        maxUses: parseInt(editForm.maxUses) || 0,
      }),
    });
    setEditId(null);
    loadCodes();
  };

  return (
    <div className="space-y-6" data-testid="admin-promo-codes-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-black text-white flex items-center gap-2">
            <Tag className="w-5 h-5 text-[#FF3B30]" /> Promo Codes
          </h1>
          <p className="text-[10px] text-[#52525B]">Create and manage discount codes</p>
        </div>
        <Button onClick={() => setShowCreate(!showCreate)}
          className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-9 text-xs font-bold"
          data-testid="create-promo-btn">
          <Plus className="w-4 h-4 mr-1" /> New Code
        </Button>
      </div>

      {msg && <p className="text-xs text-[#FF3B30]">{msg}</p>}

      {/* Create Form */}
      {showCreate && (
        <div className="bg-[#1C1C1E] border border-white/10 p-5 space-y-3" data-testid="create-promo-form">
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
            <Input value={form.code} onChange={e => setForm({ ...form, code: e.target.value.toUpperCase() })}
              placeholder="CODE" className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-10 uppercase" data-testid="promo-code-input" />
            <select value={form.discountType} onChange={e => setForm({ ...form, discountType: e.target.value })}
              className="bg-[#0A0A0A] border border-white/10 text-white h-10 px-3 text-sm" data-testid="promo-type-select">
              <option value="percentage">Percentage (%)</option>
              <option value="fixed">Fixed ($)</option>
            </select>
            <Input value={form.discountValue} onChange={e => setForm({ ...form, discountValue: e.target.value })}
              placeholder={form.discountType === 'percentage' ? '% Off' : '$ Off'} type="number"
              className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-10" data-testid="promo-value-input" />
            <Input value={form.minOrder} onChange={e => setForm({ ...form, minOrder: e.target.value })}
              placeholder="Min Order ($)" type="number"
              className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-10" />
            <Input value={form.maxUses} onChange={e => setForm({ ...form, maxUses: e.target.value })}
              placeholder="Max Uses (0=unlimited)" type="number"
              className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-10" />
            <Input value={form.expiresAt} onChange={e => setForm({ ...form, expiresAt: e.target.value })}
              type="date" className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-10" />
          </div>
          <Button onClick={createCode} className="bg-[#34C759] hover:bg-[#2CA148] text-white rounded-none h-9 text-xs font-bold" data-testid="save-promo-btn">
            Create Code
          </Button>
        </div>
      )}

      {/* Codes List */}
      <div className="space-y-2">
        {codes.map(c => (
          <div key={c.id} className={`bg-[#1C1C1E] border p-4 ${!c.isActive ? 'border-red-500/30 opacity-60' : 'border-white/5'}`} data-testid={`promo-card-${c.code}`}>
            {editId === c.id ? (
              /* Edit Mode */
              <div className="space-y-3">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-sm font-black text-[#FFD700] tracking-wider">{c.code}</span>
                  <span className="text-[10px] text-[#52525B]">editing...</span>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  <select value={editForm.discountType} onChange={e => setEditForm({ ...editForm, discountType: e.target.value })}
                    className="bg-[#0A0A0A] border border-white/10 text-white h-9 px-3 text-xs">
                    <option value="percentage">Percentage (%)</option>
                    <option value="fixed">Fixed ($)</option>
                  </select>
                  <Input value={editForm.discountValue} onChange={e => setEditForm({ ...editForm, discountValue: e.target.value })}
                    placeholder="Value" type="number" className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-9 text-xs" data-testid="edit-promo-value" />
                  <Input value={editForm.minOrder} onChange={e => setEditForm({ ...editForm, minOrder: e.target.value })}
                    placeholder="Min Order" type="number" className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-9 text-xs" />
                  <Input value={editForm.maxUses} onChange={e => setEditForm({ ...editForm, maxUses: e.target.value })}
                    placeholder="Max Uses" type="number" className="bg-[#0A0A0A] border-white/10 rounded-none text-white h-9 text-xs" />
                </div>
                <div className="flex gap-2">
                  <Button onClick={() => saveEdit(c.id)} className="bg-[#34C759] hover:bg-[#2CA148] text-white rounded-none h-8 text-xs" data-testid="save-edit-promo-btn">
                    <Check className="w-3 h-3 mr-1" /> Save
                  </Button>
                  <Button onClick={() => setEditId(null)} variant="outline" className="border-white/10 text-white rounded-none h-8 text-xs">
                    <X className="w-3 h-3 mr-1" /> Cancel
                  </Button>
                </div>
              </div>
            ) : (
              /* Display Mode */
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div>
                    <p className="text-sm font-black text-[#FFD700] tracking-wider">{c.code}</p>
                    <p className="text-xs text-white mt-1">
                      {c.discountType === 'percentage' ? (
                        <span className="flex items-center gap-1"><Percent className="w-3 h-3 text-[#FF3B30]" /> {c.discountValue}% off</span>
                      ) : (
                        <span className="flex items-center gap-1"><DollarSign className="w-3 h-3 text-[#34C759]" /> ${c.discountValue} off</span>
                      )}
                    </p>
                    <p className="text-[10px] text-[#52525B] mt-1">
                      Used: {c.usedCount || 0}{c.maxUses > 0 ? `/${c.maxUses}` : ''}
                      {c.minOrder > 0 && ` | Min: $${c.minOrder}`}
                      {c.isPartnerCode && ` | Partner Code`}
                    </p>
                  </div>
                  {c.salesCount > 0 && (
                    <div className="text-right">
                      <p className="text-xs text-[#34C759] font-bold">${c.totalRevenue?.toFixed(2) || '0.00'}</p>
                      <p className="text-[10px] text-[#52525B]">{c.salesCount} sales</p>
                    </div>
                  )}
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => startEdit(c)} className="text-[#52525B] hover:text-[#007AFF] transition-colors" data-testid={`edit-promo-${c.code}`}>
                    <Edit2 className="w-4 h-4" />
                  </button>
                  <button onClick={() => deleteCode(c.id)} className="text-[#52525B] hover:text-[#FF3B30] transition-colors" data-testid={`delete-promo-${c.code}`}>
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </div>
        ))}
        {codes.length === 0 && (
          <p className="text-center text-xs text-[#52525B] py-8">No promo codes yet.</p>
        )}
      </div>
    </div>
  );
}
