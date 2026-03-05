import { useState, useEffect } from 'react';
import { Award, Settings, Users, TrendingUp, Plus, Minus, Save, Search, ChevronDown, ChevronUp } from 'lucide-react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { useAdminAuth } from '../../context/AdminAuthContext';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const DEFAULT_TIERS = [
  { name: 'Bronze', minPoints: 0, multiplier: 1.0, color: '#CD7F32', perks: ['Earn 1 point per $1 spent', 'Access to member-only promos'] },
  { name: 'Silver', minPoints: 500, multiplier: 1.25, color: '#C0C0C0', perks: ['1.25x point multiplier on all purchases', 'All Bronze perks'] },
  { name: 'Gold', minPoints: 2000, multiplier: 1.5, color: '#FFD700', perks: ['1.5x point multiplier on all purchases', 'Price Match Guarantee access', 'Priority customer support', 'All Silver perks'] },
  { name: 'Platinum', minPoints: 5000, multiplier: 2.0, color: '#E5E4E2', perks: ['2x point multiplier on all purchases', 'Price Match Guarantee access', 'Expedited packaging', 'Exclusive Platinum-only offers', 'All Gold perks'] },
];

export default function AdminLoyaltyPage() {
  const { token } = useAdminAuth();
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const [settings, setSettings] = useState({
    pointsPerDollar: 1,
    redemptionRate: 100,
    minRedemption: 100,
    enabled: true,
    tiers: DEFAULT_TIERS,
  });
  const [customers, setCustomers] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [adjustForm, setAdjustForm] = useState({ email: '', points: 0, note: '' });
  const [showAdjust, setShowAdjust] = useState(false);
  const [showTiers, setShowTiers] = useState(false);
  const [msg, setMsg] = useState('');
  const [settingsMsg, setSettingsMsg] = useState('');

  useEffect(() => {
    fetchSettings();
    fetchCustomers();
  }, []);

  const fetchSettings = async () => {
    const res = await fetch(`${BACKEND_URL}/api/admin/loyalty/settings`, { headers });
    if (res.ok) {
      const data = await res.json();
      setSettings({
        ...data,
        tiers: data.tiers || DEFAULT_TIERS,
      });
    }
  };

  const fetchCustomers = async () => {
    const res = await fetch(`${BACKEND_URL}/api/admin/loyalty/customers`, { headers });
    if (res.ok) {
      const data = await res.json();
      setCustomers(data.customers || []);
    }
  };

  const saveSettings = async () => {
    setSettingsMsg('');
    const res = await fetch(`${BACKEND_URL}/api/admin/loyalty/settings`, {
      method: 'POST', headers, body: JSON.stringify(settings),
    });
    if (res.ok) setSettingsMsg('Settings saved');
    else setSettingsMsg('Error saving settings');
  };

  const adjustPoints = async () => {
    if (!adjustForm.email || adjustForm.points === 0) return;
    setMsg('');
    const res = await fetch(`${BACKEND_URL}/api/admin/loyalty/adjust`, {
      method: 'POST', headers, body: JSON.stringify(adjustForm),
    });
    if (res.ok) {
      const data = await res.json();
      setMsg(`Points adjusted. New balance: ${data.newBalance}`);
      setAdjustForm({ email: '', points: 0, note: '' });
      setShowAdjust(false);
      fetchCustomers();
    } else {
      const err = await res.json();
      setMsg(err.detail || 'Error');
    }
  };

  const updateTier = (index, field, value) => {
    const newTiers = [...settings.tiers];
    newTiers[index] = { ...newTiers[index], [field]: value };
    setSettings(s => ({ ...s, tiers: newTiers }));
  };

  const updatePerk = (tierIndex, perkIndex, value) => {
    const newTiers = [...settings.tiers];
    const perks = [...(newTiers[tierIndex].perks || [])];
    perks[perkIndex] = value;
    newTiers[tierIndex] = { ...newTiers[tierIndex], perks };
    setSettings(s => ({ ...s, tiers: newTiers }));
  };

  const addPerk = (tierIndex) => {
    const newTiers = [...settings.tiers];
    const perks = [...(newTiers[tierIndex].perks || []), ''];
    newTiers[tierIndex] = { ...newTiers[tierIndex], perks };
    setSettings(s => ({ ...s, tiers: newTiers }));
  };

  const removePerk = (tierIndex, perkIndex) => {
    const newTiers = [...settings.tiers];
    const perks = (newTiers[tierIndex].perks || []).filter((_, i) => i !== perkIndex);
    newTiers[tierIndex] = { ...newTiers[tierIndex], perks };
    setSettings(s => ({ ...s, tiers: newTiers }));
  };

  const filteredCustomers = customers.filter(c =>
    c.email?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    c.firstName?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    c.lastName?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const totalPoints = customers.reduce((sum, c) => sum + (c.loyaltyPoints || 0), 0);
  const activeMembers = customers.filter(c => (c.loyaltyPoints || 0) > 0).length;

  return (
    <div data-testid="admin-loyalty-page">
      <h1 className="text-2xl font-bold text-white mb-6">Loyalty Program</h1>

      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-3 mb-2">
            <Award className="w-5 h-5 text-[#FF9500]" />
            <span className="text-sm text-[#A1A1AA]">Total Points</span>
          </div>
          <p className="text-2xl font-bold text-white" data-testid="total-points-stat">{totalPoints.toLocaleString()}</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-3 mb-2">
            <Users className="w-5 h-5 text-[#007AFF]" />
            <span className="text-sm text-[#A1A1AA]">Active Members</span>
          </div>
          <p className="text-2xl font-bold text-white" data-testid="active-members-stat">{activeMembers}</p>
        </div>
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-3 mb-2">
            <TrendingUp className="w-5 h-5 text-[#34C759]" />
            <span className="text-sm text-[#A1A1AA]">Point Value</span>
          </div>
          <p className="text-2xl font-bold text-white" data-testid="point-value-stat">
            ${(totalPoints / (settings.redemptionRate || 100)).toFixed(2)}
          </p>
        </div>
        {/* Tier Breakdown */}
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <span className="text-sm text-[#A1A1AA] block mb-2">Tier Breakdown</span>
          <div className="flex gap-2">
            {(settings.tiers || DEFAULT_TIERS).map(t => {
              const count = customers.filter(c => c.tier?.name === t.name).length;
              return (
                <div key={t.name} className="text-center flex-1">
                  <p className="text-lg font-bold" style={{ color: t.color }}>{count}</p>
                  <p className="text-[10px] text-[#52525B]">{t.name}</p>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Settings */}
      <div className="bg-[#0A0A0A] border border-white/10 p-6 mb-8">
        <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
          <Settings className="w-5 h-5 text-[#FF3B30]" />
          Program Settings
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm text-[#A1A1AA] mb-1">Points earned per $1 spent</label>
            <Input
              type="number"
              step="0.1"
              value={settings.pointsPerDollar}
              onChange={e => setSettings(s => ({ ...s, pointsPerDollar: parseFloat(e.target.value) || 0 }))}
              className="bg-[#1C1C1E] border-white/10 h-10 rounded-none text-white"
              data-testid="points-per-dollar-input"
            />
          </div>
          <div>
            <label className="block text-sm text-[#A1A1AA] mb-1">Points needed for $1 discount</label>
            <Input
              type="number"
              step="1"
              value={settings.redemptionRate}
              onChange={e => setSettings(s => ({ ...s, redemptionRate: parseFloat(e.target.value) || 1 }))}
              className="bg-[#1C1C1E] border-white/10 h-10 rounded-none text-white"
              data-testid="redemption-rate-input"
            />
          </div>
          <div>
            <label className="block text-sm text-[#A1A1AA] mb-1">Minimum points to redeem</label>
            <Input
              type="number"
              step="1"
              value={settings.minRedemption}
              onChange={e => setSettings(s => ({ ...s, minRedemption: parseInt(e.target.value) || 0 }))}
              className="bg-[#1C1C1E] border-white/10 h-10 rounded-none text-white"
              data-testid="min-redemption-input"
            />
          </div>
          <div className="flex items-end">
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={settings.enabled}
                onChange={e => setSettings(s => ({ ...s, enabled: e.target.checked }))}
                className="w-4 h-4 accent-[#FF3B30]"
                data-testid="loyalty-enabled-toggle"
              />
              <span className="text-sm text-white">Program Enabled</span>
            </label>
          </div>
        </div>

        {/* Tier Settings */}
        <div className="border-t border-white/10 pt-4 mt-4">
          <button
            onClick={() => setShowTiers(!showTiers)}
            className="flex items-center gap-2 text-sm font-semibold text-white mb-3 hover:text-[#FF9500] transition-colors"
            data-testid="toggle-tiers-btn"
          >
            {showTiers ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            Tier Configuration
          </button>
          {showTiers && (
            <div className="space-y-3" data-testid="tier-settings">
              {(settings.tiers || DEFAULT_TIERS).map((tier, i) => (
                <div key={i} className="bg-[#1C1C1E] p-3 space-y-2">
                  <div className="flex items-center gap-3">
                    <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ backgroundColor: tier.color }} />
                    <Input
                      value={tier.name}
                      onChange={e => updateTier(i, 'name', e.target.value)}
                      className="bg-[#0A0A0A] border-white/10 h-8 rounded-none text-white text-sm w-28"
                      placeholder="Name"
                    />
                    <div className="flex items-center gap-1">
                      <span className="text-xs text-[#52525B]">Min:</span>
                      <Input
                        type="number"
                        value={tier.minPoints}
                        onChange={e => updateTier(i, 'minPoints', parseInt(e.target.value) || 0)}
                        className="bg-[#0A0A0A] border-white/10 h-8 rounded-none text-white text-sm w-20"
                      />
                    </div>
                    <div className="flex items-center gap-1">
                      <span className="text-xs text-[#52525B]">Multiplier:</span>
                      <Input
                        type="number"
                        step="0.05"
                        value={tier.multiplier}
                        onChange={e => updateTier(i, 'multiplier', parseFloat(e.target.value) || 1)}
                        className="bg-[#0A0A0A] border-white/10 h-8 rounded-none text-white text-sm w-20"
                      />
                    </div>
                    <div className="flex items-center gap-1">
                      <span className="text-xs text-[#52525B]">Color:</span>
                      <input
                        type="color"
                        value={tier.color}
                        onChange={e => updateTier(i, 'color', e.target.value)}
                        className="w-8 h-8 bg-transparent border-none cursor-pointer"
                      />
                    </div>
                  </div>
                  <div className="pl-6">
                    <span className="text-[10px] text-[#52525B] uppercase tracking-wider">Perks (shown on Rewards page)</span>
                    <div className="space-y-1 mt-1">
                      {(tier.perks || []).map((perk, pi) => (
                        <div key={pi} className="flex items-center gap-2">
                          <Input
                            value={perk}
                            onChange={e => updatePerk(i, pi, e.target.value)}
                            className="bg-[#0A0A0A] border-white/10 h-7 rounded-none text-white text-xs flex-1"
                            placeholder="Perk description"
                          />
                          <button onClick={() => removePerk(i, pi)} className="text-[#FF3B30] hover:text-white text-xs px-1">
                            <Minus className="w-3 h-3" />
                          </button>
                        </div>
                      ))}
                      <button onClick={() => addPerk(i)} className="flex items-center gap-1 text-[10px] text-[#34C759] hover:text-white mt-1">
                        <Plus className="w-3 h-3" /> Add perk
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="flex items-center gap-3 mt-4">
          <Button onClick={saveSettings} className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none" data-testid="save-settings-btn">
            <Save className="w-4 h-4 mr-2" /> Save Settings
          </Button>
          {settingsMsg && <span className={`text-sm ${settingsMsg.includes('Error') ? 'text-[#FF3B30]' : 'text-[#34C759]'}`}>{settingsMsg}</span>}
        </div>
      </div>

      {/* Customer Points */}
      <div className="bg-[#0A0A0A] border border-white/10 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-white">Customer Points</h2>
          <Button
            size="sm"
            onClick={() => setShowAdjust(!showAdjust)}
            className="bg-[#FF9500] hover:bg-[#E08600] text-white rounded-none"
            data-testid="adjust-points-btn"
          >
            {showAdjust ? <Minus className="w-4 h-4 mr-1" /> : <Plus className="w-4 h-4 mr-1" />}
            Adjust Points
          </Button>
        </div>

        {showAdjust && (
          <div className="bg-[#1C1C1E] p-4 mb-4 space-y-3" data-testid="adjust-form">
            <Input
              placeholder="Customer email"
              value={adjustForm.email}
              onChange={e => setAdjustForm(f => ({ ...f, email: e.target.value }))}
              className="bg-[#0A0A0A] border-white/10 h-9 rounded-none text-white"
              data-testid="adjust-email-input"
            />
            <div className="flex gap-3">
              <Input
                type="number"
                placeholder="Points (+/-)"
                value={adjustForm.points}
                onChange={e => setAdjustForm(f => ({ ...f, points: parseInt(e.target.value) || 0 }))}
                className="bg-[#0A0A0A] border-white/10 h-9 rounded-none text-white flex-1"
                data-testid="adjust-points-input"
              />
              <Input
                placeholder="Reason (optional)"
                value={adjustForm.note}
                onChange={e => setAdjustForm(f => ({ ...f, note: e.target.value }))}
                className="bg-[#0A0A0A] border-white/10 h-9 rounded-none text-white flex-1"
              />
            </div>
            <div className="flex items-center gap-3">
              <Button size="sm" onClick={adjustPoints} className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none" data-testid="confirm-adjust-btn">
                Confirm Adjustment
              </Button>
              {msg && <span className={`text-sm ${msg.includes('Error') ? 'text-[#FF3B30]' : 'text-[#34C759]'}`}>{msg}</span>}
            </div>
          </div>
        )}

        <div className="relative mb-4">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
          <Input
            placeholder="Search customers..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            className="pl-9 bg-[#1C1C1E] border-white/10 h-9 rounded-none text-white"
            data-testid="loyalty-search-input"
          />
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-white/10 text-[#A1A1AA]">
                <th className="text-left py-2 px-3">Customer</th>
                <th className="text-left py-2 px-3">Email</th>
                <th className="text-center py-2 px-3">Tier</th>
                <th className="text-right py-2 px-3">Points</th>
                <th className="text-right py-2 px-3">Lifetime</th>
                <th className="text-right py-2 px-3">Value</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.map(c => (
                <tr key={c.email} className="border-b border-white/5 hover:bg-white/[0.02]" data-testid={`loyalty-row-${c.email}`}>
                  <td className="py-2.5 px-3 text-white">{c.firstName} {c.lastName}</td>
                  <td className="py-2.5 px-3 text-[#A1A1AA]">{c.email}</td>
                  <td className="py-2.5 px-3 text-center">
                    {c.tier && (
                      <span
                        className="px-2 py-0.5 text-[10px] font-bold uppercase"
                        style={{ color: c.tier.color, backgroundColor: `${c.tier.color}20` }}
                      >
                        {c.tier.name}
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-right font-semibold text-[#FF9500]">{(c.loyaltyPoints || 0).toLocaleString()}</td>
                  <td className="py-2.5 px-3 text-right text-[#FFD700]" data-testid={`lifetime-pts-loyalty-${c.email}`}>{(c.lifetimePoints || c.loyaltyPoints || 0).toLocaleString()}</td>
                  <td className="py-2.5 px-3 text-right text-[#A1A1AA]">${((c.loyaltyPoints || 0) / (settings.redemptionRate || 100)).toFixed(2)}</td>
                </tr>
              ))}
              {filteredCustomers.length === 0 && (
                <tr>
                  <td colSpan="6" className="py-8 text-center text-[#52525B]">No customers found</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
