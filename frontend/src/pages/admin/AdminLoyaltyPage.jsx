import { useState, useEffect } from 'react';
import { Award, Settings, Users, TrendingUp, Plus, Minus, Save, Search } from 'lucide-react';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { useAdminAuth } from '../../context/AdminAuthContext';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export default function AdminLoyaltyPage() {
  const { token } = useAdminAuth();
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const [settings, setSettings] = useState({
    pointsPerDollar: 1,
    redemptionRate: 100,
    minRedemption: 100,
    enabled: true,
  });
  const [customers, setCustomers] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [adjustForm, setAdjustForm] = useState({ email: '', points: 0, note: '' });
  const [showAdjust, setShowAdjust] = useState(false);
  const [msg, setMsg] = useState('');
  const [settingsMsg, setSettingsMsg] = useState('');

  useEffect(() => {
    fetchSettings();
    fetchCustomers();
  }, []);

  const fetchSettings = async () => {
    const res = await fetch(`${BACKEND_URL}/api/admin/loyalty/settings`, { headers });
    if (res.ok) setSettings(await res.json());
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
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="bg-[#0A0A0A] border border-white/10 p-5">
          <div className="flex items-center gap-3 mb-2">
            <Award className="w-5 h-5 text-[#FF9500]" />
            <span className="text-sm text-[#A1A1AA]">Total Points Outstanding</span>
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
            <span className="text-sm text-[#A1A1AA]">Point Value Outstanding</span>
          </div>
          <p className="text-2xl font-bold text-white" data-testid="point-value-stat">
            ${(totalPoints / (settings.redemptionRate || 100)).toFixed(2)}
          </p>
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
        <div className="flex items-center gap-3">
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
                <th className="text-right py-2 px-3">Points</th>
                <th className="text-right py-2 px-3">Value</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.map(c => (
                <tr key={c.email} className="border-b border-white/5 hover:bg-white/[0.02]" data-testid={`loyalty-row-${c.email}`}>
                  <td className="py-2.5 px-3 text-white">{c.firstName} {c.lastName}</td>
                  <td className="py-2.5 px-3 text-[#A1A1AA]">{c.email}</td>
                  <td className="py-2.5 px-3 text-right font-semibold text-[#FF9500]">{(c.loyaltyPoints || 0).toLocaleString()}</td>
                  <td className="py-2.5 px-3 text-right text-[#A1A1AA]">${((c.loyaltyPoints || 0) / (settings.redemptionRate || 100)).toFixed(2)}</td>
                </tr>
              ))}
              {filteredCustomers.length === 0 && (
                <tr>
                  <td colSpan="4" className="py-8 text-center text-[#52525B]">No customers found</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
