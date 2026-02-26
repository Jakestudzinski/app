import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Share2, ToggleLeft, ToggleRight, RefreshCw, Award, Clock, Users, FileText } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Checkbox } from '../../components/ui/checkbox';

export default function AdminReferralsPage() {
  const { token } = useAdminAuth();
  const [enabled, setEnabled] = useState(false);
  const [referrals, setReferrals] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [notifySubs, setNotifySubs] = useState(true);
  const [toggling, setToggling] = useState(false);
  const [tab, setTab] = useState('referrals');
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    try {
      const [statusRes, refRes, logRes] = await Promise.all([
        fetch(`${API}/api/referral-program/status`).then(r => r.json()),
        fetch(`${API}/api/admin/referrals`, { headers }).then(r => r.json()),
        fetch(`${API}/api/admin/referral-logs`, { headers }).then(r => r.json()),
      ]);
      setEnabled(statusRes.enabled);
      setReferrals(refRes.referrals || []);
      setLogs(logRes.logs || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [token]);

  const toggleProgram = async () => {
    setToggling(true);
    const newEnabled = !enabled;
    await fetch(`${API}/api/admin/referral-program/toggle`, {
      method: 'POST', headers,
      body: JSON.stringify({ enabled: newEnabled, notifySubscribers: notifySubs }),
    });
    setEnabled(newEnabled);
    setToggling(false);
    fetchData();
  };

  const processRewards = async () => {
    const res = await fetch(`${API}/api/admin/referrals/process-rewards`, { method: 'POST', headers });
    const d = await res.json();
    alert(`Issued ${d.issued} reward(s)`);
    fetchData();
  };

  const statusColor = {
    active: 'bg-[#34C759]/20 text-[#34C759]',
    pending_reward: 'bg-[#FF9500]/20 text-[#FF9500]',
    rewarded: 'bg-[#007AFF]/20 text-[#007AFF]',
    expired: 'bg-[#52525B]/20 text-[#52525B]',
  };

  const stats = {
    total: referrals.length,
    active: referrals.filter(r => r.status === 'active').length,
    pendingReward: referrals.filter(r => r.status === 'pending_reward').length,
    rewarded: referrals.filter(r => r.status === 'rewarded').length,
  };

  return (
    <div data-testid="admin-referrals-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Referral Program</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            {enabled ? <span className="text-[#34C759]">Active</span> : <span className="text-[#FF3B30]">Disabled</span>}
            {' '} | {stats.total} referrals | {stats.rewarded} rewarded
          </p>
        </div>
        <div className="flex gap-2 items-center">
          <Button onClick={processRewards} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none h-9" data-testid="process-rewards-btn">
            <Award className="w-4 h-4 mr-1" /> Process Rewards
          </Button>
          <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Toggle */}
      <div className="bg-[#0A0A0A] border border-white/10 p-4 mb-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button onClick={toggleProgram} disabled={toggling} className="flex items-center gap-2" data-testid="toggle-referral-btn">
            {enabled
              ? <ToggleRight className="w-8 h-8 text-[#34C759]" />
              : <ToggleLeft className="w-8 h-8 text-[#52525B]" />
            }
            <span className="text-sm font-semibold text-white">{enabled ? 'Program Active' : 'Program Disabled'}</span>
          </button>
        </div>
        <div className="flex items-center gap-3">
          <Checkbox
            checked={notifySubs}
            onCheckedChange={setNotifySubs}
            className="border-white/20"
            data-testid="notify-subscribers-checkbox"
          />
          <span className="text-xs text-[#A1A1AA]">Notify mailing list on toggle</span>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total', value: stats.total, icon: Share2, color: '#FF3B30' },
          { label: 'Active', value: stats.active, icon: Users, color: '#34C759' },
          { label: 'Pending Reward', value: stats.pendingReward, icon: Clock, color: '#FF9500' },
          { label: 'Rewarded', value: stats.rewarded, icon: Award, color: '#007AFF' },
        ].map(s => (
          <div key={s.label} className="bg-[#0A0A0A] border border-white/10 p-4">
            <s.icon className="w-5 h-5 mb-2" style={{ color: s.color }} />
            <p className="text-xl font-bold text-white">{s.value}</p>
            <p className="text-xs text-[#A1A1AA]">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-4 border-b border-white/10">
        {[
          { id: 'referrals', label: 'Referrals', icon: Share2 },
          { id: 'logs', label: 'Activity Log', icon: FileText },
        ].map(t => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex items-center gap-2 px-4 py-2.5 text-sm border-b-2 -mb-px ${
              tab === t.id ? 'text-white border-[#FF3B30]' : 'text-[#A1A1AA] border-transparent'
            }`}
          >
            <t.icon className="w-4 h-4" /> {t.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : tab === 'referrals' ? (
        <div className="space-y-2">
          {referrals.length === 0 ? (
            <p className="text-[#A1A1AA]">No referrals yet.</p>
          ) : referrals.map(ref => (
            <div key={ref.id} className="bg-[#0A0A0A] border border-white/10 p-4" data-testid={`referral-${ref.referralCode}`}>
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-3">
                  <span className="text-sm font-bold text-[#FF3B30] font-mono">{ref.referralCode}</span>
                  <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${statusColor[ref.status] || ''}`}>{ref.status?.replace('_', ' ')}</span>
                </div>
                <span className="text-xs text-[#52525B]">{ref.createdAt?.slice(0, 10)}</span>
              </div>
              <p className="text-sm text-[#A1A1AA]">Referrer: {ref.referrerEmail}</p>
              <p className="text-sm text-[#A1A1AA]">Purchases: {ref.referredPurchases?.length || 0}</p>
              {ref.discountCode && <p className="text-sm text-[#34C759]">Reward: {ref.discountCode}</p>}
              {ref.rewardEligibleAt && ref.status === 'pending_reward' && (
                <p className="text-xs text-[#FF9500] mt-1">Reward eligible: {ref.rewardEligibleAt.slice(0, 10)}</p>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-1">
          {logs.length === 0 ? (
            <p className="text-[#A1A1AA]">No activity yet.</p>
          ) : logs.map(log => (
            <div key={log.id} className="flex items-center gap-4 px-4 py-2 bg-[#0A0A0A] border border-white/5 text-sm">
              <span className="text-xs text-[#52525B] w-36">{log.createdAt?.slice(0, 16)}</span>
              <span className="text-[#FF3B30] font-mono text-xs w-40">{log.event}</span>
              <span className="text-[#A1A1AA] text-xs truncate flex-1">{JSON.stringify(log.data)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
