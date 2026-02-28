import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Crown, Clock, Check, X, AlertTriangle, ExternalLink, Search, RefreshCw, Shield, ShieldAlert } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Textarea } from '../../components/ui/textarea';

const PRELOADED_RESPONSES = {
  approved: "Your price match request has been approved! We've verified the competitor's price and beaten it by $1. Your new price has been applied and is valid for 24 hours.",
  denied: "After careful review, we were unable to verify the competitor's price from the URL provided. This may be due to a temporary listing, a different product variant, or the URL no longer being active. Please try submitting again with a direct product page link.",
  below_threshold: "We appreciate you bringing this to our attention! Unfortunately, the verified price falls below our minimum match threshold for this product. We suggest using your reward points to bring the price down further — your loyalty deserves to be rewarded!",
  high_risk_url: "We're sorry, but we were unable to process your price match request. Our security team identified the submitted URL as potentially unsafe — it exhibited indicators associated with malware, phishing, or other online threats. For your safety and ours, we are unable to verify pricing from sites that do not meet our security standards. If you believe this was an error, please reach out to our support team at support@redpep.shop with the product details and we'll be happy to assist you.",
};

export default function AdminPriceMatchPage() {
  const { token } = useAdminAuth();
  const [requests, setRequests] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState('requests');
  const [respondingId, setRespondingId] = useState(null);
  const [responseForm, setResponseForm] = useState({ action: '', verifiedPrice: '', adminNote: '' });
  const [filter, setFilter] = useState('pending');
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    const [reqRes, logRes] = await Promise.all([
      fetch(`${API}/api/admin/price-match/requests`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/price-match/log`, { headers }).then(r => r.json()),
    ]);
    setRequests(reqRes.requests || []);
    setLogs(logRes.logs || []);
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [token]);

  const startRespond = (req, action) => {
    setRespondingId(req.requestId);
    setResponseForm({
      action,
      verifiedPrice: action === 'approved' ? req.claimedPrice?.toString() || '' : '',
      adminNote: PRELOADED_RESPONSES[action],
    });
  };

  const submitResponse = async (requestId) => {
    await fetch(`${API}/api/admin/price-match/requests/${requestId}/respond`, {
      method: 'POST', headers,
      body: JSON.stringify(responseForm),
    });
    setRespondingId(null);
    setResponseForm({ action: '', verifiedPrice: '', adminNote: '' });
    fetchData();
  };

  const pendingCount = requests.filter(r => r.status === 'pending').length;
  const highRiskCount = requests.filter(r => r.highRisk).length;
  const filteredRequests = filter === 'all' ? requests : 
    filter === 'high_risk' ? requests.filter(r => r.highRisk) :
    requests.filter(r => r.status === filter);

  const statusBadge = (status) => {
    const map = {
      pending: { bg: 'bg-[#FF9500]/20', text: 'text-[#FF9500]', label: 'Pending' },
      approved: { bg: 'bg-[#34C759]/20', text: 'text-[#34C759]', label: 'Approved' },
      denied: { bg: 'bg-[#FF3B30]/20', text: 'text-[#FF3B30]', label: 'Denied' },
      below_threshold: { bg: 'bg-[#FF9500]/20', text: 'text-[#FF9500]', label: 'Below Threshold' },
      high_risk_url: { bg: 'bg-[#FF3B30]/20', text: 'text-[#FF3B30]', label: 'High Risk URL' },
    };
    const s = map[status] || map.pending;
    return <span className={`${s.bg} ${s.text} px-2 py-0.5 text-[10px] font-bold uppercase`}>{s.label}</span>;
  };

  return (
    <div data-testid="admin-price-match-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Crown className="w-5 h-5 text-[#FFD700]" /> Price Match Requests
          </h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            {pendingCount > 0 ? <span className="text-[#FF9500]">{pendingCount} pending</span> : 'No pending requests'}
            {' | '}{requests.length} total requests | {logs.length} total matches
          </p>
        </div>
        <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
          <RefreshCw className="w-4 h-4" />
        </Button>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b border-white/10 pb-1">
        <button
          onClick={() => setTab('requests')}
          className={`px-4 py-2 text-xs font-bold uppercase tracking-wider ${tab === 'requests' ? 'text-[#FFD700] border-b-2 border-[#FFD700]' : 'text-[#52525B]'}`}
        >
          Requests {pendingCount > 0 && <span className="bg-[#FF3B30] text-white px-1.5 py-0.5 text-[9px] ml-1">{pendingCount}</span>}
        </button>
        <button
          onClick={() => setTab('log')}
          className={`px-4 py-2 text-xs font-bold uppercase tracking-wider ${tab === 'log' ? 'text-[#FFD700] border-b-2 border-[#FFD700]' : 'text-[#52525B]'}`}
        >
          Match Log
        </button>
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : tab === 'requests' ? (
        <>
          {/* Filter */}
          <div className="flex gap-2 mb-4">
            {['pending', 'high_risk', 'approved', 'denied', 'below_threshold', 'all'].map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`text-[10px] font-bold uppercase px-3 py-1 ${filter === f ? (f === 'high_risk' ? 'bg-[#FF3B30]/20 text-[#FF3B30]' : 'bg-white/10 text-white') : (f === 'high_risk' && highRiskCount > 0 ? 'text-[#FF3B30] animate-pulse' : 'text-[#52525B] hover:text-white')}`}
                data-testid={`filter-${f}`}
              >
                {f === 'below_threshold' ? 'Below Min' : f === 'high_risk' ? `High Risk${highRiskCount > 0 ? ` (${highRiskCount})` : ''}` : f}
              </button>
            ))}
          </div>

          {filteredRequests.length === 0 ? (
            <div className="text-center py-12 bg-[#0A0A0A] border border-white/5">
              <Crown className="w-8 h-8 text-[#52525B] mx-auto mb-3" />
              <p className="text-[#A1A1AA] text-sm">No {filter === 'all' ? '' : filter} requests</p>
            </div>
          ) : (
            <div className="space-y-2">
              {filteredRequests.map(req => (
                <div key={req.requestId} className="bg-[#0A0A0A] border border-white/5" data-testid={`request-${req.requestId}`}>
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-3">
                        {statusBadge(req.status)}
                        {req.highRisk && (
                          <span className="bg-[#FF3B30]/20 text-[#FF3B30] px-2 py-0.5 text-[10px] font-bold uppercase flex items-center gap-1" data-testid={`high-risk-${req.requestId}`}>
                            <AlertTriangle className="w-3 h-3" /> HIGH RISK
                          </span>
                        )}
                        <span className="text-sm font-semibold text-white">{req.productId}</span>
                        <span className="text-[10px] text-[#52525B]">#{req.requestId}</span>
                      </div>
                      <span className="text-[10px] text-[#52525B]">
                        {new Date(req.createdAt).toLocaleString()}
                      </span>
                    </div>
                    {req.highRisk && req.riskReasons?.length > 0 && (
                      <div className="mb-2 flex items-center gap-2 text-[10px] text-[#FF3B30] bg-[#FF3B30]/5 px-2 py-1">
                        <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                        {req.riskReasons.join(' | ')}
                        {req.ip_address && <span className="text-[#52525B]">IP: {req.ip_address}</span>}
                      </div>
                    )}

                    {/* URL Security Scan Results */}
                    {req.urlScan && (
                      <div className={`mb-2 p-2 border text-[10px] ${
                        req.urlScan.riskLevel === 'high' ? 'bg-[#FF3B30]/5 border-[#FF3B30]/20' :
                        req.urlScan.riskLevel === 'medium' ? 'bg-[#FF9500]/5 border-[#FF9500]/20' :
                        'bg-[#34C759]/5 border-[#34C759]/20'
                      }`} data-testid={`url-scan-${req.requestId}`}>
                        <div className="flex items-center gap-2 mb-1">
                          {req.urlScan.riskLevel === 'high' ? (
                            <ShieldAlert className="w-3.5 h-3.5 text-[#FF3B30]" />
                          ) : req.urlScan.riskLevel === 'medium' ? (
                            <Shield className="w-3.5 h-3.5 text-[#FF9500]" />
                          ) : (
                            <Shield className="w-3.5 h-3.5 text-[#34C759]" />
                          )}
                          <span className={`font-bold uppercase ${
                            req.urlScan.riskLevel === 'high' ? 'text-[#FF3B30]' :
                            req.urlScan.riskLevel === 'medium' ? 'text-[#FF9500]' : 'text-[#34C759]'
                          }`}>
                            URL Security: {req.urlScan.riskLevel} risk (score: {req.urlScan.riskScore})
                          </span>
                          <span className="text-[#52525B] ml-auto">{req.urlScan.domain} | {req.urlScan.usesHttps ? 'HTTPS' : 'HTTP'}</span>
                        </div>
                        {req.urlScan.risks?.length > 0 && (
                          <div className="space-y-0.5 mt-1">
                            {req.urlScan.risks.map((r, i) => (
                              <div key={i} className="flex items-center gap-1 text-[#FF3B30]">
                                <X className="w-2.5 h-2.5 flex-shrink-0" /> {r}
                              </div>
                            ))}
                          </div>
                        )}
                        {req.urlScan.warnings?.length > 0 && (
                          <div className="space-y-0.5 mt-1">
                            {req.urlScan.warnings.map((w, i) => (
                              <div key={i} className="flex items-center gap-1 text-[#FF9500]">
                                <AlertTriangle className="w-2.5 h-2.5 flex-shrink-0" /> {w}
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                    <div className="grid grid-cols-4 gap-4 text-xs mb-2">
                      <div>
                        <p className="text-[10px] text-[#52525B]">Customer</p>
                        <p className="text-white">{req.customerName || req.email}</p>
                        <p className="text-[10px] text-[#52525B]">{req.email}</p>
                      </div>
                      <div>
                        <p className="text-[10px] text-[#52525B]">Tier</p>
                        <p className="text-[#FFD700] font-bold">{req.tier}</p>
                      </div>
                      <div>
                        <p className="text-[10px] text-[#52525B]">Claimed Price</p>
                        <p className="text-white font-bold">${req.claimedPrice?.toFixed(2)}</p>
                      </div>
                      <div>
                        <p className="text-[10px] text-[#52525B]">Competitor URL</p>
                        <a href={req.competitorUrl} target="_blank" rel="noopener noreferrer"
                          className="text-[#007AFF] hover:underline flex items-center gap-1 text-xs truncate">
                          <ExternalLink className="w-3 h-3 flex-shrink-0" />
                          {req.competitorUrl?.replace(/^https?:\/\//, '').substring(0, 40)}...
                        </a>
                      </div>
                    </div>

                    {req.adminResponse && (
                      <div className="mt-2 p-2 bg-[#111] border border-white/5 text-xs text-[#A1A1AA]">
                        <p className="text-[10px] text-[#52525B] mb-1">Response: {req.respondedAt && new Date(req.respondedAt).toLocaleString()}</p>
                        {req.adminResponse}
                      </div>
                    )}

                    {/* Action buttons for pending */}
                    {req.status === 'pending' && respondingId !== req.requestId && (
                      <div className="flex gap-2 mt-3">
                        <Button size="sm" onClick={() => startRespond(req, 'approved')}
                          className="bg-[#34C759] hover:bg-[#2da84c] text-white rounded-none h-7 text-[10px]"
                          data-testid={`approve-${req.requestId}`}>
                          <Check className="w-3 h-3 mr-1" /> Approve
                        </Button>
                        <Button size="sm" onClick={() => startRespond(req, 'denied')}
                          className="bg-[#FF3B30] hover:bg-[#D62F24] text-white rounded-none h-7 text-[10px]"
                          data-testid={`deny-${req.requestId}`}>
                          <X className="w-3 h-3 mr-1" /> Deny
                        </Button>
                        <Button size="sm" onClick={() => startRespond(req, 'below_threshold')}
                          className="bg-[#FF9500] hover:bg-[#E08800] text-white rounded-none h-7 text-[10px]"
                          data-testid={`threshold-${req.requestId}`}>
                          <AlertTriangle className="w-3 h-3 mr-1" /> Below Threshold
                        </Button>
                        <Button size="sm" onClick={() => startRespond(req, 'high_risk_url')}
                          className="bg-[#8B0000] hover:bg-[#6B0000] text-white rounded-none h-7 text-[10px]"
                          data-testid={`high-risk-${req.requestId}`}>
                          <ShieldAlert className="w-3 h-3 mr-1" /> High Risk URL
                        </Button>
                      </div>
                    )}

                    {/* Response form */}
                    {respondingId === req.requestId && (
                      <div className="mt-3 p-3 bg-[#111] border border-white/10 space-y-3" data-testid={`response-form-${req.requestId}`}>
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-bold text-white uppercase">
                            {responseForm.action === 'approved' ? '✓ Approve' : responseForm.action === 'denied' ? '✗ Deny' : responseForm.action === 'high_risk_url' ? '⛔ High Risk URL' : '⚠ Below Threshold'}
                          </span>
                          <button onClick={() => setRespondingId(null)} className="text-[10px] text-[#52525B] hover:text-white ml-auto">Cancel</button>
                        </div>
                        {responseForm.action === 'approved' && (
                          <div>
                            <label className="text-[10px] text-[#52525B] uppercase mb-1 block">Verified Price ($)</label>
                            <Input type="number" step="0.01" value={responseForm.verifiedPrice}
                              onChange={e => setResponseForm(f => ({ ...f, verifiedPrice: e.target.value }))}
                              className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-7 w-40"
                              data-testid={`verified-price-${req.requestId}`} />
                            <p className="text-[9px] text-[#52525B] mt-1">Customer will get this - $1</p>
                          </div>
                        )}
                        <div>
                          <label className="text-[10px] text-[#52525B] uppercase mb-1 block">Response to Customer</label>
                          <Textarea value={responseForm.adminNote}
                            onChange={e => setResponseForm(f => ({ ...f, adminNote: e.target.value }))}
                            className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs min-h-[60px]"
                            data-testid={`admin-note-${req.requestId}`} />
                        </div>
                        <Button size="sm" onClick={() => submitResponse(req.requestId)}
                          className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none h-8 text-xs font-bold"
                          data-testid={`send-response-${req.requestId}`}>
                          Send Response & Email Customer
                        </Button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      ) : (
        /* Match Log Tab */
        <div className="space-y-1">
          <div className="grid grid-cols-6 gap-3 px-4 py-2 text-[10px] text-[#52525B] uppercase tracking-wider">
            <div>Date</div>
            <div>Customer</div>
            <div>Product</div>
            <div>Competitor $</div>
            <div>Matched $</div>
            <div>Type</div>
          </div>
          {logs.length === 0 ? (
            <p className="text-[#52525B] text-sm text-center py-8">No matches logged yet</p>
          ) : logs.map((log, i) => (
            <div key={i} className="grid grid-cols-6 gap-3 px-4 py-3 bg-[#0A0A0A] border border-white/5 items-center text-xs">
              <div className="text-[#52525B]">{new Date(log.createdAt).toLocaleDateString()}</div>
              <div className="text-white truncate">{log.email}</div>
              <div className="text-white">{log.productId}</div>
              <div className="text-[#A1A1AA]">{log.competitorPrice ? `$${log.competitorPrice.toFixed(2)}` : '—'}</div>
              <div className="text-[#34C759] font-bold">{log.matchedPrice ? `$${log.matchedPrice.toFixed(2)}` : '—'}</div>
              <div>{statusBadge(log.status)}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
