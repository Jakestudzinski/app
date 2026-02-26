import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { MessageSquare, Mail, ChevronDown, ChevronUp, Trash2, ShieldBan, ShieldCheck, Globe } from 'lucide-react';
import { Button } from '../../components/ui/button';

export default function AdminMessagesPage() {
  const { token } = useAdminAuth();
  const [messages, setMessages] = useState([]);
  const [bannedIps, setBannedIps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);
  const [showBanned, setShowBanned] = useState(false);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}` };

  const fetchMessages = () => {
    fetch(`${API}/api/admin/messages`, { headers })
      .then(r => r.json())
      .then(d => setMessages(d.messages || []))
      .catch(console.error);
  };

  const fetchBannedIps = () => {
    fetch(`${API}/api/admin/banned-ips`, { headers })
      .then(r => r.json())
      .then(d => setBannedIps(d.bannedIps || []))
      .catch(console.error);
  };

  useEffect(() => {
    Promise.all([
      fetch(`${API}/api/admin/messages`, { headers }).then(r => r.json()),
      fetch(`${API}/api/admin/banned-ips`, { headers }).then(r => r.json()),
    ]).then(([m, b]) => {
      setMessages(m.messages || []);
      setBannedIps(b.bannedIps || []);
    }).catch(console.error).finally(() => setLoading(false));
  }, [token, API]);

  const deleteMessage = async (msgId) => {
    if (!confirm('Delete this message permanently?')) return;
    const res = await fetch(`${API}/api/admin/messages/${msgId}`, { method: 'DELETE', headers });
    if (res.ok) {
      setMessages(prev => prev.filter(m => m.id !== msgId));
      if (expanded === msgId) setExpanded(null);
    }
  };

  const banIp = async (ip, name) => {
    if (!ip || ip === 'unknown') return alert('No IP address recorded for this message.');
    if (!confirm(`Ban IP ${ip} (from ${name})? They won't be able to send new messages.`)) return;
    const res = await fetch(`${API}/api/admin/ban-ip`, {
      method: 'POST', headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify({ ip_address: ip, reason: `Banned from contact messages - ${name}` }),
    });
    if (res.ok) {
      fetchBannedIps();
    } else {
      const d = await res.json().catch(() => ({}));
      alert(d.detail || 'Failed to ban IP');
    }
  };

  const unbanIp = async (banId) => {
    if (!confirm('Unban this IP?')) return;
    const res = await fetch(`${API}/api/admin/banned-ips/${banId}`, { method: 'DELETE', headers });
    if (res.ok) setBannedIps(prev => prev.filter(b => b.id !== banId));
  };

  const bannedIpSet = new Set(bannedIps.map(b => b.ip_address));

  return (
    <div data-testid="admin-messages-page">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-white">Contact Messages</h1>
        <Button
          variant="outline"
          onClick={() => setShowBanned(!showBanned)}
          className="border-white/10 text-[#A1A1AA] rounded-none h-9 text-xs gap-2"
          data-testid="toggle-banned-ips-btn"
        >
          <ShieldBan className="w-3.5 h-3.5" />
          Banned IPs ({bannedIps.length})
        </Button>
      </div>

      {/* Banned IPs Panel */}
      {showBanned && (
        <div className="mb-6 bg-[#0A0A0A] border border-[#FF3B30]/20 p-4" data-testid="banned-ips-panel">
          <h3 className="text-sm font-bold text-[#FF3B30] mb-3 flex items-center gap-2">
            <ShieldBan className="w-4 h-4" /> Banned IP Addresses
          </h3>
          {bannedIps.length === 0 ? (
            <p className="text-sm text-[#52525B]">No banned IPs</p>
          ) : (
            <div className="space-y-2">
              {bannedIps.map(b => (
                <div key={b.id} className="flex items-center justify-between bg-[#111] border border-white/5 px-3 py-2">
                  <div className="flex items-center gap-3">
                    <Globe className="w-3.5 h-3.5 text-[#FF3B30]" />
                    <span className="text-sm text-white font-mono">{b.ip_address}</span>
                    {b.reason && <span className="text-xs text-[#52525B]">{b.reason}</span>}
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-[10px] text-[#52525B]">{b.createdAt?.slice(0, 10)}</span>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={() => unbanIp(b.id)}
                      className="h-7 text-xs text-[#34C759] hover:text-[#34C759] hover:bg-[#34C759]/10"
                      data-testid={`unban-${b.id}`}
                    >
                      <ShieldCheck className="w-3 h-3 mr-1" /> Unban
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : messages.length === 0 ? (
        <p className="text-[#A1A1AA]">No messages yet.</p>
      ) : (
        <div className="space-y-2">
          {messages.map(msg => (
            <div key={msg.id} className="bg-[#0A0A0A] border border-white/10">
              <button
                onClick={() => setExpanded(expanded === msg.id ? null : msg.id)}
                className="w-full flex items-center justify-between p-4 text-left hover:bg-white/[0.02]"
              >
                <div className="flex items-center gap-4 flex-wrap">
                  <span className={`w-2 h-2 rounded-full ${msg.status === 'new' ? 'bg-[#FF3B30]' : 'bg-[#52525B]'}`} />
                  <span className="text-sm font-semibold text-white">{msg.name}</span>
                  <span className="text-sm text-[#A1A1AA]">{msg.subject}</span>
                  <span className="text-xs text-[#52525B] bg-[#1C1C1E] px-2 py-0.5">{msg.inquiryType}</span>
                  {msg.ip_address && bannedIpSet.has(msg.ip_address) && (
                    <span className="text-[10px] text-[#FF3B30] bg-[#FF3B30]/10 px-2 py-0.5 font-bold">BANNED</span>
                  )}
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-[#52525B]">{msg.createdAt?.slice(0, 10)}</span>
                  {expanded === msg.id ? <ChevronUp className="w-4 h-4 text-[#52525B]" /> : <ChevronDown className="w-4 h-4 text-[#52525B]" />}
                </div>
              </button>
              {expanded === msg.id && (
                <div className="border-t border-white/10 p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Mail className="w-4 h-4 text-[#FF3B30]" />
                      <a href={`mailto:${msg.email}`} className="text-sm text-[#FF3B30]">{msg.email}</a>
                      {msg.ip_address && (
                        <span className="text-xs text-[#52525B] font-mono ml-2">IP: {msg.ip_address}</span>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {msg.ip_address && !bannedIpSet.has(msg.ip_address) && (
                        <Button
                          size="sm"
                          variant="ghost"
                          onClick={() => banIp(msg.ip_address, msg.name)}
                          className="h-7 text-xs text-[#FF9500] hover:text-[#FF9500] hover:bg-[#FF9500]/10"
                          data-testid={`ban-ip-${msg.id}`}
                        >
                          <ShieldBan className="w-3 h-3 mr-1" /> Ban IP
                        </Button>
                      )}
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => deleteMessage(msg.id)}
                        className="h-7 text-xs text-[#FF3B30] hover:text-[#FF3B30] hover:bg-[#FF3B30]/10"
                        data-testid={`delete-msg-${msg.id}`}
                      >
                        <Trash2 className="w-3 h-3 mr-1" /> Delete
                      </Button>
                    </div>
                  </div>
                  <div className="bg-[#050505] border border-white/5 p-4">
                    <p className="text-sm text-white whitespace-pre-wrap">{msg.message}</p>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
