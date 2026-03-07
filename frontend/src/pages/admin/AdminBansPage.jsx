import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';
import { ShieldBan, Plus, Trash2, Globe, Mail, MapPin, Hash, User, AlertTriangle } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

const BAN_TYPES = [
  { value: 'ip', label: 'IP Address', icon: Globe, placeholder: 'e.g. 192.168.1.1' },
  { value: 'state', label: 'State', icon: MapPin, placeholder: 'e.g. California' },
  { value: 'zip', label: 'Zip Code', icon: Hash, placeholder: 'e.g. 90210' },
  { value: 'name', label: 'Name', icon: User, placeholder: 'e.g. John Doe' },
  { value: 'email', label: 'Email', icon: Mail, placeholder: 'e.g. spam@example.com' },
];

export default function AdminBansPage() {
  const { token } = useAdminAuth();
  const [bans, setBans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newType, setNewType] = useState('ip');
  const [newValue, setNewValue] = useState('');
  const [newReason, setNewReason] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [filterType, setFilterType] = useState('all');

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchBans = async () => {
    setLoading(true);
    const res = await fetch(`${API}/api/admin/bans`, { headers });
    const data = await res.json();
    setBans(data.bans || []);
    setLoading(false);
  };

  useEffect(() => { fetchBans(); }, []);

  const addBan = async () => {
    if (!newValue.trim()) return;
    setSaving(true);
    setError('');
    const res = await fetch(`${API}/api/admin/bans`, {
      method: 'POST', headers,
      body: JSON.stringify({ type: newType, value: newValue.trim(), reason: newReason.trim() }),
    });
    if (res.ok) {
      setNewValue('');
      setNewReason('');
      fetchBans();
    } else {
      const d = await res.json();
      setError(d.detail || 'Failed to add ban');
    }
    setSaving(false);
  };

  const removeBan = async (banId) => {
    await fetch(`${API}/api/admin/bans/${banId}`, { method: 'DELETE', headers });
    fetchBans();
  };

  const filtered = filterType === 'all' ? bans : bans.filter(b => b.type === filterType);
  const currentType = BAN_TYPES.find(t => t.value === newType);

  return (
    <div className="space-y-6" data-testid="admin-bans-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#FF3B30]/20 flex items-center justify-center">
            <ShieldBan className="w-5 h-5 text-[#FF3B30]" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white">Order Bans</h1>
            <p className="text-xs text-[#52525B]">Block IPs, states, zip codes, names, or emails from placing orders</p>
          </div>
        </div>
        <div className="text-sm text-[#A1A1AA]">{bans.length} active ban{bans.length !== 1 ? 's' : ''}</div>
      </div>

      {/* Add Ban Form */}
      <div className="bg-[#0A0A0A] border border-white/10 p-5" data-testid="add-ban-form">
        <h2 className="text-sm font-bold text-white uppercase tracking-wider mb-4">Add New Ban</h2>
        <div className="flex flex-wrap gap-2 mb-3">
          {BAN_TYPES.map(t => (
            <button
              key={t.value}
              onClick={() => setNewType(t.value)}
              className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold border transition-colors ${
                newType === t.value
                  ? 'bg-[#FF3B30] border-[#FF3B30] text-white'
                  : 'bg-[#1C1C1E] border-white/10 text-[#A1A1AA] hover:border-white/30'
              }`}
              data-testid={`ban-type-${t.value}`}
            >
              <t.icon className="w-3 h-3" /> {t.label}
            </button>
          ))}
        </div>
        <div className="flex gap-2">
          <Input
            value={newValue}
            onChange={e => { setNewValue(e.target.value); setError(''); }}
            placeholder={currentType?.placeholder || 'Enter value'}
            className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10 flex-1"
            data-testid="ban-value-input"
          />
          <Input
            value={newReason}
            onChange={e => setNewReason(e.target.value)}
            placeholder="Reason (optional)"
            className="bg-[#1C1C1E] border-white/10 rounded-none text-white h-10 w-48"
            data-testid="ban-reason-input"
          />
          <Button
            onClick={addBan}
            disabled={saving || !newValue.trim()}
            className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-10 px-5 font-bold"
            data-testid="add-ban-btn"
          >
            <Plus className="w-4 h-4 mr-1" /> Ban
          </Button>
        </div>
        {error && (
          <div className="flex items-center gap-2 text-[#FF3B30] text-xs mt-2">
            <AlertTriangle className="w-3 h-3" /> {error}
          </div>
        )}
      </div>

      {/* Filter */}
      <div className="flex gap-2">
        <button
          onClick={() => setFilterType('all')}
          className={`px-3 py-1 text-xs font-semibold border transition-colors ${
            filterType === 'all' ? 'bg-white/10 border-white/20 text-white' : 'bg-transparent border-white/5 text-[#52525B] hover:text-[#A1A1AA]'
          }`}
        >
          All ({bans.length})
        </button>
        {BAN_TYPES.map(t => {
          const count = bans.filter(b => b.type === t.value).length;
          return (
            <button
              key={t.value}
              onClick={() => setFilterType(t.value)}
              className={`px-3 py-1 text-xs font-semibold border transition-colors ${
                filterType === t.value ? 'bg-white/10 border-white/20 text-white' : 'bg-transparent border-white/5 text-[#52525B] hover:text-[#A1A1AA]'
              }`}
            >
              {t.label} ({count})
            </button>
          );
        })}
      </div>

      {/* Ban List */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="w-6 h-6 border-2 border-[#FF3B30] border-t-transparent rounded-full animate-spin" />
        </div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-12 text-[#52525B]">
          <ShieldBan className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p className="text-sm">No bans yet</p>
        </div>
      ) : (
        <div className="space-y-1">
          {filtered.map(ban => {
            const typeInfo = BAN_TYPES.find(t => t.value === ban.type);
            const Icon = typeInfo?.icon || Globe;
            return (
              <div
                key={ban.id}
                className="flex items-center justify-between bg-[#0A0A0A] border border-white/5 px-4 py-3 hover:border-white/10 transition-colors"
                data-testid={`ban-${ban.id}`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-7 h-7 bg-[#FF3B30]/10 flex items-center justify-center">
                    <Icon className="w-3.5 h-3.5 text-[#FF3B30]" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-[#FF3B30] font-bold uppercase">{ban.type}</span>
                      <span className="text-sm text-white font-mono">{ban.displayValue || ban.value}</span>
                    </div>
                    {ban.reason && <p className="text-[10px] text-[#52525B] mt-0.5">{ban.reason}</p>}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-[10px] text-[#52525B]">
                    {ban.createdAt ? new Date(ban.createdAt).toLocaleDateString() : ''}
                  </span>
                  <Button
                    onClick={() => removeBan(ban.id)}
                    variant="ghost"
                    className="h-7 w-7 p-0 text-[#52525B] hover:text-[#FF3B30] hover:bg-[#FF3B30]/10"
                    data-testid={`remove-ban-${ban.id}`}
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </Button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
