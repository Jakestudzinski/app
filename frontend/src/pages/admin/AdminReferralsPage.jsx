import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Share2, ToggleLeft, ToggleRight, RefreshCw, Award, Clock, Users, FileText, Trophy, TrendingUp, CheckCircle, XCircle, Plus, Gift } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Checkbox } from '../../components/ui/checkbox';

export default function AdminReferralsPage() {
  const { token } = useAdminAuth();
  const [enabled, setEnabled] = useState(false);
  const [referrals, setReferrals] = useState([]);
  const [logs, setLogs] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [contest, setContest] = useState(null);
  const [winners, setWinners] = useState([]);
  const [loading, setLoading] = useState(true);
  const [notifySubs, setNotifySubs] = useState(true);
  const [toggling, setToggling] = useState(false);
  const [tab, setTab] = useState('claims');
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    try {
      const [statusRes, refRes, logRes, analyticsRes, contestRes, winnersRes] = await Promise.all([
        fetch(`${API}/api/referral-program/status`).then(r => r.json()),
        fetch(`${API}/api/admin/referrals`, { headers }).then(r => r.json()),
        fetch(`${API}/api/admin/referral-logs`, { headers }).then(r => r.json()),
        fetch(`${API}/api/admin/referral-analytics`, { headers }).then(r => r.json()),
        fetch(`${API}/api/admin/referral-contest`, { headers }).then(r => r.json()),
        fetch(`${API}/api/admin/referral-contest/winners`, { headers }).then(r => r.json()),
      ]);
      setEnabled(statusRes.enabled);
      setReferrals(refRes.referrals || []);
      setLogs(logRes.logs || []);
      setAnalytics(analyticsRes);
      setContest(contestRes);
      setWinners(winnersRes.winners || []);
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

  const approveClaim = async (claimId) => {
    const res = await fetch(`${API}/api/admin/social-referral-claims/${claimId}/approve`, { method: 'POST', headers });
    if (res.ok) fetchData();
    else { const d = await res.json(); alert(d.detail || 'Error'); }
  };

  const rejectClaim = async (claimId) => {
    await fetch(`${API}/api/admin/social-referral-claims/${claimId}/reject`, { method: 'POST', headers });
    fetchData();
  };

  const addBuy = async (claimId) => {
    await fetch(`${API}/api/admin/social-referral-claims/${claimId}/add-buy`, { method: 'POST', headers });
    fetchData();
  };

  const generateWinnerCode = async (email, cycleId) => {
    if (!confirm(`Award $200 in REWARD POINTS to ${email}?`)) return;
    const res = await fetch(`${API}/api/admin/referral-contest/generate-winner-code`, {
      method: 'POST', headers,
      body: JSON.stringify({ email, contestCycleId: cycleId }),
    });
    if (res.ok) {
      const d = await res.json();
      alert(`$200 in reward points awarded to: ${d.winner}\nPoints: ${d.pointsAwarded?.toLocaleString()}`);
      fetchData();
    }
  };

  const statusColor = {
    active: 'bg-[#34C759]/20 text-[#34C759]',
    pending_reward: 'bg-[#FF9500]/20 text-[#FF9500]',
    rewarded: 'bg-[#007AFF]/20 text-[#007AFF]',
    expired: 'bg-[#52525B]/20 text-[#52525B]',
    pending: 'bg-[#FF9500]/20 text-[#FF9500]',
    approved: 'bg-[#34C759]/20 text-[#34C759]',
    rejected: 'bg-[#FF3B30]/20 text-[#FF3B30]',
  };

  const cycle = analytics?.currentCycle || contest?.currentCycle;

  return (
    <div data-testid="admin-referrals-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Referral Program</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            {enabled ? <span className="text-[#34C759]">Active</span> : <span className="text-[#FF3B30]">Disabled</span>}
            {cycle && <span className="text-[#52525B]"> | Cycle ends {cycle.endDate?.slice(0,10)} ({cycle.daysRemaining}d left)</span>}
          </p>
        </div>
        <div className="flex gap-2 items-center">
          <Button onClick={processRewards} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none h-9 text-xs" data-testid="process-rewards-btn">
            <Award className="w-4 h-4 mr-1" /> Process Rewards
          </Button>
          <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
            <RefreshCw className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Toggle */}
      <div className="bg-[#0A0A0A] border border-white/10 p-4 mb-6 flex items-center justify-between">
        <button onClick={toggleProgram} disabled={toggling} className="flex items-center gap-2" data-testid="toggle-referral-btn">
          {enabled ? <ToggleRight className="w-8 h-8 text-[#34C759]" /> : <ToggleLeft className="w-8 h-8 text-[#52525B]" />}
          <span className="text-sm font-semibold text-white">{enabled ? 'Program Active' : 'Program Disabled'}</span>
        </button>
        <div className="flex items-center gap-3">
          <Checkbox checked={notifySubs} onCheckedChange={setNotifySubs} className="border-white/20" />
          <span className="text-xs text-[#A1A1AA]">Notify mailing list on toggle</span>
        </div>
      </div>

      {/* Analytics Stats */}
      {analytics && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-6">
          {[
            { label: 'Total Claims', value: analytics.totalClaims, icon: Share2, color: '#FF3B30' },
            { label: 'Pending', value: analytics.pendingClaims, icon: Clock, color: '#FF9500' },
            { label: 'Approved', value: analytics.approvedClaims, icon: CheckCircle, color: '#34C759' },
            { label: 'Cycle Claims', value: analytics.cycleClaims, icon: TrendingUp, color: '#007AFF' },
            { label: 'Cycle Buys', value: analytics.cycleBuys, icon: Users, color: '#FFD700' },
          ].map(s => (
            <div key={s.label} className="bg-[#0A0A0A] border border-white/10 p-3">
              <s.icon className="w-4 h-4 mb-1" style={{ color: s.color }} />
              <p className="text-lg font-bold text-white">{s.value}</p>
              <p className="text-[10px] text-[#A1A1AA]">{s.label}</p>
            </div>
          ))}
        </div>
      )}

      {/* Platform breakdown */}
      {analytics?.platforms && Object.keys(analytics.platforms).length > 0 && (
        <div className="flex gap-3 mb-6">
          {Object.entries(analytics.platforms).map(([platform, count]) => (
            <div key={platform} className="bg-[#0A0A0A] border border-white/10 px-4 py-2">
              <span className="text-xs text-[#A1A1AA] capitalize">{platform}</span>
              <span className="ml-2 text-sm font-bold text-white">{count}</span>
            </div>
          ))}
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-1 mb-4 border-b border-white/10 overflow-x-auto">
        {[
          { id: 'claims', label: 'Social Claims', icon: Share2 },
          { id: 'contest', label: 'Contest', icon: Trophy },
          { id: 'winners', label: 'Winners', icon: Gift },
          { id: 'referrals', label: 'Code Referrals', icon: Users },
          { id: 'logs', label: 'Activity Log', icon: FileText },
        ].map(t => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex items-center gap-1.5 px-3 py-2 text-xs whitespace-nowrap border-b-2 -mb-px ${
              tab === t.id ? 'text-white border-[#FF3B30]' : 'text-[#A1A1AA] border-transparent'
            }`}
            data-testid={`tab-${t.id}`}
          >
            <t.icon className="w-3.5 h-3.5" /> {t.label}
          </button>
        ))}
      </div>

      {loading ? <p className="text-[#A1A1AA]">Loading...</p> : (
        <>
          {/* Social Claims Tab */}
          {tab === 'claims' && (
            <div className="space-y-2" data-testid="claims-tab">
              {(!contest?.allClaims || contest.allClaims.length === 0) ? (
                <p className="text-[#A1A1AA] text-sm">No social media claims yet.</p>
              ) : contest.allClaims.map(claim => (
                <div key={claim.id} className="bg-[#0A0A0A] border border-white/10 p-4" data-testid={`claim-${claim.id}`}>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <span className="text-xs font-bold text-white capitalize">{claim.platform}</span>
                      <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${statusColor[claim.status] || ''}`}>{claim.status}</span>
                    </div>
                    <span className="text-xs text-[#52525B]">{claim.createdAt?.slice(0, 10)}</span>
                  </div>
                  <p className="text-sm text-[#A1A1AA]">{claim.email}</p>
                  <a href={claim.postUrl} target="_blank" rel="noopener noreferrer" className="text-xs text-[#007AFF] hover:underline break-all">{claim.postUrl}</a>
                  <p className="text-xs text-[#52525B] mt-1">IP: {claim.ip} | Buys: <span className="text-[#FFD700] font-bold">{claim.referredBuys || 0}</span></p>
                  {claim.promoCode && <p className="text-xs text-[#34C759] mt-1">Code: {claim.promoCode}</p>}

                  <div className="flex gap-2 mt-3">
                    {claim.status === 'pending' && (
                      <>
                        <Button size="sm" onClick={() => approveClaim(claim.id)} className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-7 text-xs" data-testid={`approve-${claim.id}`}>
                          <CheckCircle className="w-3 h-3 mr-1" /> Approve
                        </Button>
                        <Button size="sm" onClick={() => rejectClaim(claim.id)} variant="outline" className="border-[#FF3B30]/30 text-[#FF3B30] rounded-none h-7 text-xs" data-testid={`reject-${claim.id}`}>
                          <XCircle className="w-3 h-3 mr-1" /> Reject
                        </Button>
                      </>
                    )}
                    {claim.status === 'approved' && (
                      <Button size="sm" onClick={() => addBuy(claim.id)} variant="outline" className="border-[#FFD700]/30 text-[#FFD700] rounded-none h-7 text-xs" data-testid={`add-buy-${claim.id}`}>
                        <Plus className="w-3 h-3 mr-1" /> Add Referred Buy
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Contest Tab */}
          {tab === 'contest' && (
            <div data-testid="contest-tab">
              {cycle && (
                <div className="bg-gradient-to-br from-[#FFD700]/10 to-[#FF9500]/5 border border-[#FFD700]/20 p-5 mb-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Trophy className="w-5 h-5 text-[#FFD700]" />
                    <h3 className="text-base font-bold text-[#FFD700]">Current 90-Day Contest</h3>
                  </div>
                  <div className="grid grid-cols-3 gap-4 text-sm">
                    <div>
                      <p className="text-[#52525B] text-xs">Start</p>
                      <p className="text-white font-semibold">{cycle.startDate?.slice(0, 10)}</p>
                    </div>
                    <div>
                      <p className="text-[#52525B] text-xs">End</p>
                      <p className="text-white font-semibold">{cycle.endDate?.slice(0, 10)}</p>
                    </div>
                    <div>
                      <p className="text-[#52525B] text-xs">Days Left</p>
                      <p className="text-[#FFD700] font-bold text-lg">{cycle.daysRemaining}</p>
                    </div>
                  </div>
                </div>
              )}

              <h3 className="text-sm font-bold text-white mb-3">Leaderboard (by referred buys)</h3>
              {(!contest?.standings || contest.standings.length === 0) ? (
                <p className="text-[#A1A1AA] text-sm">No approved claims with buys this cycle.</p>
              ) : (
                <div className="space-y-2">
                  {contest.standings.map((s, i) => (
                    <div key={s.id} className={`bg-[#0A0A0A] border ${i === 0 ? 'border-[#FFD700]/40' : 'border-white/10'} p-4 flex items-center justify-between`} data-testid={`standing-${i}`}>
                      <div className="flex items-center gap-4">
                        <span className={`text-lg font-bold ${i === 0 ? 'text-[#FFD700]' : i === 1 ? 'text-[#C0C0C0]' : i === 2 ? 'text-[#CD7F32]' : 'text-[#52525B]'}`}>
                          #{i + 1}
                        </span>
                        <div>
                          <p className="text-sm text-white font-semibold">{s.email}</p>
                          <p className="text-xs text-[#52525B]">{s.platform} | {s.createdAt?.slice(0, 10)}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-4">
                        <div className="text-right">
                          <p className="text-xl font-bold text-[#FFD700]">{s.referredBuys || 0}</p>
                          <p className="text-[10px] text-[#52525B]">buys</p>
                        </div>
                        {i === 0 && (
                          <Button
                            size="sm"
                            onClick={() => generateWinnerCode(s.email, cycle?.cycleId)}
                            className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none h-8 text-xs font-bold"
                            data-testid="generate-winner-code-btn"
                          >
                            <Trophy className="w-3 h-3 mr-1" /> Award $200 Points
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Winners Tab */}
          {tab === 'winners' && (
            <div data-testid="winners-tab">
              <h3 className="text-sm font-bold text-white mb-3">Contest Winners Log</h3>
              {winners.length === 0 ? (
                <p className="text-[#A1A1AA] text-sm">No winners yet. The first 90-day cycle started March 1st.</p>
              ) : (
                <div className="space-y-2">
                  {winners.map(w => (
                    <div key={w.id} className="bg-[#0A0A0A] border border-[#FFD700]/20 p-4 flex items-center justify-between" data-testid={`winner-${w.id}`}>
                      <div>
                        <p className="text-sm text-white font-semibold flex items-center gap-2">
                          <Trophy className="w-4 h-4 text-[#FFD700]" /> {w.email}
                        </p>
                        <p className="text-xs text-[#52525B] mt-1">
                          Cycle: {w.contestCycleId} | Awarded: {w.awardedAt?.slice(0, 10)} | By: {w.awardedBy}
                        </p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-mono font-bold text-[#34C759]">{w.pointsAwarded ? `${w.pointsAwarded.toLocaleString()} pts` : w.promoCode}</p>
                        <p className="text-[10px] text-[#52525B]">{w.pointsAwarded ? `${w.pointsAwarded.toLocaleString()} pts` : w.promoCode || '$200 in reward points'}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Code Referrals Tab */}
          {tab === 'referrals' && (
            <div className="space-y-2">
              {referrals.length === 0 ? (
                <p className="text-[#A1A1AA]">No code referrals yet.</p>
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
                </div>
              ))}
            </div>
          )}

          {/* Activity Log Tab */}
          {tab === 'logs' && (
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
        </>
      )}
    </div>
  );
}
