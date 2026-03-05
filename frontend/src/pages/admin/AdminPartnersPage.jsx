import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Users, Plus, Trash2, Edit2, DollarSign, Check, X, Eye, CreditCard, ChevronDown, ChevronUp, MousePointerClick, TrendingUp, Banknote } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

export default function AdminPartnersPage() {
  const { token } = useAdminAuth();
  const [partners, setPartners] = useState([]);
  const [payPeriod, setPayPeriod] = useState(null);
  const [showCreate, setShowCreate] = useState(false);
  const [expandedId, setExpandedId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [form, setForm] = useState({ username: '', password: '', name: '', promoCode: '', commissionRate: 0.20, promoDiscount: 10, compensationType: 'revenue_share', rewardPointsPerPeriod: 0 });
  const [editId, setEditId] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [msg, setMsg] = useState('');
  const [logPaymentId, setLogPaymentId] = useState(null);
  const [logForm, setLogForm] = useState({ amount: '', method: '', note: '', periodLabel: '' });

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const loadPartners = () => {
    fetch(`${API}/api/admin/partners`, { headers }).then(r => r.json()).then(d => {
      setPartners(d.partners || []);
      setPayPeriod(d.currentPayPeriod || null);
    }).catch(() => {});
  };

  useEffect(() => { loadPartners(); }, []);

  const createPartner = async () => {
    const res = await fetch(`${API}/api/admin/partners`, {
      method: 'POST', headers,
      body: JSON.stringify({
        ...form,
        promoDiscount: parseFloat(form.promoDiscount) || 0,
        rewardPointsPerPeriod: parseInt(form.rewardPointsPerPeriod) || 0,
      }),
    });
    if (res.ok) {
      setShowCreate(false);
      setForm({ username: '', password: '', name: '', promoCode: '', commissionRate: 0.20, promoDiscount: 10, compensationType: 'revenue_share', rewardPointsPerPeriod: 0 });
      loadPartners();
      setMsg('Partner created!');
      setTimeout(() => setMsg(''), 2000);
    } else {
      const err = await res.json();
      setMsg(err.detail || 'Error');
    }
  };

  const updatePartner = async (id) => {
    await fetch(`${API}/api/admin/partners/${id}`, { method: 'PUT', headers, body: JSON.stringify(editForm) });
    setEditId(null);
    loadPartners();
  };

  const deletePartner = async (id) => {
    if (!window.confirm('Delete this partner? This removes their promo code and all access.')) return;
    await fetch(`${API}/api/admin/partners/${id}`, { method: 'DELETE', headers });
    loadPartners();
  };

  const loadDetail = async (id) => {
    if (expandedId === id) { setExpandedId(null); return; }
    const res = await fetch(`${API}/api/admin/partners/${id}/detail`, { headers });
    const d = await res.json();
    setDetail(d);
    setExpandedId(id);
  };

  const markPaid = async (partnerId) => {
    if (!detail?.currentPeriod) return;
    await fetch(`${API}/api/admin/partners/${partnerId}/mark-paid`, {
      method: 'POST', headers,
      body: JSON.stringify({
        periodLabel: detail.currentPeriod.label,
        periodStart: detail.currentPeriod.start,
        periodEnd: detail.currentPeriod.end,
        amount: detail.currentPeriod.commission,
      }),
    });
    loadDetail(partnerId);
  };

  const logPayment = async (partnerId) => {
    const amount = parseFloat(logForm.amount);
    if (!amount || amount <= 0) { setMsg('Enter a valid amount'); return; }
    const res = await fetch(`${API}/api/admin/partners/${partnerId}/log-payment`, {
      method: 'POST', headers,
      body: JSON.stringify({
        amount,
        method: logForm.method,
        note: logForm.note,
        periodLabel: logForm.periodLabel || 'Manual Payment',
      }),
    });
    if (res.ok) {
      setLogPaymentId(null);
      setLogForm({ amount: '', method: '', note: '', periodLabel: '' });
      loadDetail(partnerId);
      setMsg('Payment logged!');
      setTimeout(() => setMsg(''), 2000);
    } else {
      const err = await res.json();
      setMsg(err.detail || 'Error logging payment');
    }
  };

  return (
    <div className="space-y-6" data-testid="admin-partners-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-black text-white tracking-tight flex items-center gap-2">
            <Users className="w-5 h-5 text-[#FF3B30]" /> Partners
          </h1>
          <p className="text-[10px] text-[#52525B]">Manage influencer & affiliate partners</p>
        </div>
        <Button onClick={() => setShowCreate(!showCreate)}
          className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-8 text-xs font-bold"
          data-testid="create-partner-btn">
          <Plus className="w-3.5 h-3.5 mr-1" /> New Partner
        </Button>
      </div>

      {msg && <p className="text-xs text-[#34C759]">{msg}</p>}

      {/* Pay Period Info */}
      {payPeriod && (
        <div className="bg-[#111] border border-[#FFD700]/20 p-3 flex items-center gap-4 text-[10px]">
          <CreditCard className="w-4 h-4 text-[#FFD700] flex-shrink-0" />
          <span className="text-[#FFD700] uppercase font-bold">Current Pay Period: {payPeriod.label}</span>
          <span className="text-[#52525B]">|</span>
          <span className="text-[#A1A1AA]">Periods: 1st–15th & 16th–End of Month</span>
        </div>
      )}

      {/* Create Form */}
      {showCreate && (
        <div className="bg-[#1C1C1E] border border-[#FF3B30]/20 p-4 space-y-3" data-testid="create-partner-form">
          <h3 className="text-xs font-bold text-[#FF3B30] uppercase">Create Partner</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
            <Input value={form.name} onChange={e => setForm(f => ({...f, name: e.target.value}))}
              placeholder="Display Name" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" />
            <Input value={form.username} onChange={e => setForm(f => ({...f, username: e.target.value}))}
              placeholder="Username" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" />
            <Input type="password" value={form.password} onChange={e => setForm(f => ({...f, password: e.target.value}))}
              placeholder="Password" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" />
            <Input value={form.promoCode} onChange={e => setForm(f => ({...f, promoCode: e.target.value.toUpperCase()}))}
              placeholder="PROMO CODE" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8 font-mono" />
            <Input type="number" step="1" value={form.promoDiscount}
              onChange={e => setForm(f => ({...f, promoDiscount: parseFloat(e.target.value) || 0}))}
              placeholder="Promo % Off" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" data-testid="partner-promo-discount" />
            <Input type="number" step="0.01" value={form.commissionRate}
              onChange={e => setForm(f => ({...f, commissionRate: parseFloat(e.target.value) || 0}))}
              placeholder="Commission Rate (0.20 = 20%)" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" />
          </div>
          <div className="flex items-center gap-4 mt-2">
            <span className="text-[10px] text-[#52525B] uppercase tracking-wider font-bold">Compensation:</span>
            <label className="flex items-center gap-1.5 cursor-pointer">
              <input type="radio" name="compType" checked={form.compensationType === 'revenue_share'}
                onChange={() => setForm(f => ({...f, compensationType: 'revenue_share'}))}
                className="accent-[#FF3B30]" />
              <span className="text-xs text-white">Revenue Share</span>
            </label>
            <label className="flex items-center gap-1.5 cursor-pointer">
              <input type="radio" name="compType" checked={form.compensationType === 'reward_points'}
                onChange={() => setForm(f => ({...f, compensationType: 'reward_points'}))}
                className="accent-[#FFD700]" />
              <span className="text-xs text-white">Reward Points</span>
            </label>
            {form.compensationType === 'reward_points' && (
              <Input type="number" value={form.rewardPointsPerPeriod}
                onChange={e => setForm(f => ({...f, rewardPointsPerPeriod: parseInt(e.target.value) || 0}))}
                placeholder="Points/Period" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8 w-32" data-testid="partner-reward-points" />
            )}
          </div>
          <Button onClick={createPartner} className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-8 text-xs px-4 font-bold">
            <Check className="w-3 h-3 mr-1" /> Create Partner
          </Button>
          <p className="text-[9px] text-[#52525B]">Commission rate: 0.20 = 20%. Promo % Off: discount given to their customers. A promo code will be auto-created.</p>
        </div>
      )}

      {/* Partners List */}
      <div className="space-y-2">
        {partners.map(p => (
          <div key={p.partnerId} className="bg-[#1C1C1E] border border-white/5">
            <div className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className={`w-2 h-2 rounded-full ${p.isActive ? 'bg-[#34C759]' : 'bg-[#FF3B30]'}`} />
                <div>
                  <p className="text-sm font-bold text-white">{p.name}</p>
                  <p className="text-[10px] text-[#52525B] font-mono">@{p.username} | Code: <span className="text-[#FFD700]">{p.promoCode}</span> | Rate: {(p.commissionRate * 100).toFixed(0)}% | {p.compensationType === 'reward_points' ? <span className="text-[#AF52DE]">Points ({p.rewardPointsPerPeriod?.toLocaleString() || 0}/period)</span> : <span className="text-[#34C759]">Revenue Share</span>}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="text-right mr-2">
                  <p className="text-xs text-[#34C759] font-bold">${p.totalCommission.toFixed(2)}</p>
                  <p className="text-[10px] text-[#52525B]">{p.totalOrders} orders</p>
                </div>
                <div className="text-right mr-2">
                  <div className="flex items-center gap-1 justify-end">
                    <MousePointerClick className="w-3 h-3 text-[#FF6B35]" />
                    <p className="text-[10px] text-[#FF6B35] font-bold">{p.periodClicks || 0}</p>
                  </div>
                  <div className="flex items-center gap-1 justify-end">
                    <TrendingUp className="w-3 h-3 text-[#AF52DE]" />
                    <p className="text-[10px] text-[#AF52DE] font-bold">{p.periodConversion || 0}%</p>
                  </div>
                  <p className="text-[8px] text-[#52525B]">period clicks/conv</p>
                </div>
                {editId === p.partnerId ? (
                  <div className="flex flex-col gap-2">
                    <div className="flex items-center gap-1">
                      <Input value={editForm.name || ''} onChange={e => setEditForm(f => ({...f, name: e.target.value}))}
                        className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-7 w-28" placeholder="Name" />
                      <Input value={editForm.commissionRate || ''} onChange={e => setEditForm(f => ({...f, commissionRate: parseFloat(e.target.value) || 0}))}
                        className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-7 w-16" placeholder="Rate" />
                      <Input type="number" value={editForm.promoDiscount ?? ''} onChange={e => setEditForm(f => ({...f, promoDiscount: parseFloat(e.target.value) || 0}))}
                        className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-7 w-20" placeholder="Promo %" data-testid="edit-promo-discount" />
                      <Input value={editForm.password || ''} onChange={e => setEditForm(f => ({...f, password: e.target.value}))}
                        className="bg-[#0A0A0A] border-[#FF9500]/30 rounded-none text-white text-xs h-7 w-28" placeholder="New password" data-testid="edit-password" type="password" />
                    </div>
                    <div className="flex items-center gap-2">
                      <label className="flex items-center gap-1 cursor-pointer">
                        <input type="radio" name={`editComp-${p.partnerId}`} checked={editForm.compensationType === 'revenue_share'}
                          onChange={() => setEditForm(f => ({...f, compensationType: 'revenue_share'}))}
                          className="accent-[#FF3B30]" />
                        <span className="text-[10px] text-white">Rev Share</span>
                      </label>
                      <label className="flex items-center gap-1 cursor-pointer">
                        <input type="radio" name={`editComp-${p.partnerId}`} checked={editForm.compensationType === 'reward_points'}
                          onChange={() => setEditForm(f => ({...f, compensationType: 'reward_points'}))}
                          className="accent-[#FFD700]" />
                        <span className="text-[10px] text-white">Points</span>
                      </label>
                      {editForm.compensationType === 'reward_points' && (
                        <Input type="number" value={editForm.rewardPointsPerPeriod ?? ''} onChange={e => setEditForm(f => ({...f, rewardPointsPerPeriod: parseInt(e.target.value) || 0}))}
                          className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-7 w-24" placeholder="Pts/Period" data-testid="edit-reward-points" />
                      )}
                      <Button size="sm" onClick={() => updatePartner(p.partnerId)} className="bg-[#34C759] text-white rounded-none h-7 text-xs px-2"><Check className="w-3 h-3" /></Button>
                      <Button size="sm" onClick={() => setEditId(null)} className="bg-[#52525B] text-white rounded-none h-7 text-xs px-2"><X className="w-3 h-3" /></Button>
                    </div>
                  </div>
                ) : (
                  <>
                    <Button size="sm" onClick={() => loadDetail(p.partnerId)}
                      className="bg-[#1C1C1E] border border-white/10 text-white rounded-none h-7 text-[10px]"
                      data-testid={`view-partner-${p.partnerId}`}>
                      {expandedId === p.partnerId ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                    </Button>
                    <Button size="sm" onClick={() => { setEditId(p.partnerId); setEditForm({ commissionRate: p.commissionRate, name: p.name, compensationType: p.compensationType || 'revenue_share', rewardPointsPerPeriod: p.rewardPointsPerPeriod || 0, promoDiscount: p.promoDiscount || 0 }); }}
                      className="bg-[#1C1C1E] border border-white/10 text-white rounded-none h-7 text-[10px]"><Edit2 className="w-3 h-3" /></Button>
                    <Button size="sm" onClick={() => deletePartner(p.partnerId)}
                      className="bg-[#FF3B30]/10 border border-[#FF3B30]/20 text-[#FF3B30] rounded-none h-7 text-[10px]"><Trash2 className="w-3 h-3" /></Button>
                  </>
                )}
              </div>
            </div>

            {/* Expanded Detail */}
            {expandedId === p.partnerId && detail && (
              <div className="border-t border-white/5 p-4 space-y-4 bg-[#0A0A0A]">
                {/* Payment Info */}
                <div className="flex items-center gap-4 text-xs">
                  <span className="text-[#52525B]">Payment:</span>
                  {detail.partner.paymentMethod ? (
                    <span className="text-white font-bold">{detail.partner.paymentMethod.toUpperCase()} — {detail.partner.paymentHandle}</span>
                  ) : (
                    <span className="text-[#FF9500]">Not configured</span>
                  )}
                </div>

                {/* Current Period */}
                <div className="bg-[#111] border border-[#FFD700]/20 p-3 flex items-center justify-between">
                  <div>
                    <p className="text-[10px] text-[#FFD700] uppercase font-bold">Current Period: {detail.currentPeriod.label}</p>
                    <p className="text-lg font-black text-white">${detail.currentPeriod.commission.toFixed(2)}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button size="sm" onClick={() => { setLogPaymentId(p.partnerId); setLogForm({ amount: '', method: '', note: '', periodLabel: '' }); }}
                      className="bg-[#FF9500] hover:bg-[#E08600] text-white rounded-none h-7 text-[10px] font-bold"
                      data-testid={`log-payment-${p.partnerId}`}>
                      <Banknote className="w-3 h-3 mr-1" /> Log Payment
                    </Button>
                    {detail.currentPeriod.commission > 0 && (
                      <Button size="sm" onClick={() => markPaid(p.partnerId)}
                        className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-7 text-[10px] font-bold"
                        data-testid={`mark-paid-${p.partnerId}`}>
                        <CreditCard className="w-3 h-3 mr-1" /> Mark as Paid
                      </Button>
                    )}
                  </div>
                </div>

                {/* Log Payment Modal */}
                {logPaymentId === p.partnerId && (
                  <div className="bg-[#1C1C1E] border border-[#FF9500]/30 p-4 space-y-3" data-testid="log-payment-modal">
                    <div className="flex items-center justify-between">
                      <h4 className="text-xs font-bold text-[#FF9500] uppercase">Log Manual Payment</h4>
                      <button onClick={() => setLogPaymentId(null)} className="text-[#52525B] hover:text-white"><X className="w-4 h-4" /></button>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <Input type="number" step="0.01" value={logForm.amount}
                        onChange={e => setLogForm(f => ({...f, amount: e.target.value}))}
                        placeholder="Amount ($)" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8"
                        data-testid="log-payment-amount" />
                      <select value={logForm.method}
                        onChange={e => setLogForm(f => ({...f, method: e.target.value}))}
                        className="bg-[#0A0A0A] border border-white/10 text-white text-xs h-8 px-2"
                        data-testid="log-payment-method">
                        <option value="">Select method</option>
                        <option value="cashapp">CashApp</option>
                        <option value="paypal">PayPal</option>
                        <option value="zelle">Zelle</option>
                        <option value="bank_transfer">Bank Transfer</option>
                        <option value="cash">Cash</option>
                        <option value="other">Other</option>
                      </select>
                      <Input value={logForm.periodLabel}
                        onChange={e => setLogForm(f => ({...f, periodLabel: e.target.value}))}
                        placeholder="Period label (optional)" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8"
                        data-testid="log-payment-period" />
                      <Input value={logForm.note}
                        onChange={e => setLogForm(f => ({...f, note: e.target.value}))}
                        placeholder="Note (optional)" className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8"
                        data-testid="log-payment-note" />
                    </div>
                    <Button size="sm" onClick={() => logPayment(p.partnerId)}
                      className="bg-[#FF9500] hover:bg-[#E08600] text-white rounded-none h-8 text-xs px-4 font-bold"
                      data-testid="log-payment-submit">
                      <Check className="w-3 h-3 mr-1" /> Log Payment
                    </Button>
                  </div>
                )}

                {/* Recent Commissions */}
                {detail.commissions?.length > 0 && (
                  <div>
                    <p className="text-[10px] text-[#52525B] uppercase mb-2">Recent Orders</p>
                    <div className="space-y-1 max-h-40 overflow-y-auto">
                      {detail.commissions.slice(0, 10).map((c, i) => (
                        <div key={i} className="flex items-center justify-between bg-[#1C1C1E] p-2 text-[10px]">
                          <span className="text-[#A1A1AA] font-mono">{c.orderId}</span>
                          <span className="text-white">{c.customerEmail}</span>
                          <span className="text-[#A1A1AA]">${c.commissionableAmount?.toFixed(2)}</span>
                          <span className="text-[#34C759] font-bold">${c.commissionEarned?.toFixed(2)}</span>
                          <span className="text-[#52525B]">{c.createdAt?.slice(0, 10)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Payout History */}
                {detail.payouts?.length > 0 && (
                  <div>
                    <p className="text-[10px] text-[#52525B] uppercase mb-2">Payout History</p>
                    {detail.payouts.map((po, i) => (
                      <div key={i} className="flex items-center justify-between bg-[#1C1C1E] p-2 text-[10px] mb-1">
                        <span className="text-[#A1A1AA]">{po.periodLabel}</span>
                        {po.method && <span className="text-[#AF52DE] uppercase text-[9px]">{po.method}</span>}
                        <span className="text-[#34C759] font-bold">${po.amount?.toFixed(2)}</span>
                        <span className="text-[#34C759] bg-[#34C759]/10 px-2 py-0.5">PAID</span>
                        <span className="text-[#52525B]">{po.createdAt?.slice(0, 10)}</span>
                        {po.note && <span className="text-[#A1A1AA] italic truncate max-w-[120px]" title={po.note}>{po.note}</span>}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
        {partners.length === 0 && (
          <p className="text-xs text-[#52525B] text-center py-8">No partners yet. Click "New Partner" to add one.</p>
        )}
      </div>
    </div>
  );
}
