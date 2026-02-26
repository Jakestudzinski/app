import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { MessageSquare, Mail, ChevronDown, ChevronUp } from 'lucide-react';

export default function AdminMessagesPage() {
  const { token } = useAdminAuth();
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    fetch(`${API}/api/admin/messages`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.json())
      .then(d => setMessages(d.messages || []))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [token, API]);

  return (
    <div data-testid="admin-messages-page">
      <h1 className="text-2xl font-bold text-white mb-6">Contact Messages</h1>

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
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-[#52525B]">{msg.createdAt?.slice(0, 10)}</span>
                  {expanded === msg.id ? <ChevronUp className="w-4 h-4 text-[#52525B]" /> : <ChevronDown className="w-4 h-4 text-[#52525B]" />}
                </div>
              </button>
              {expanded === msg.id && (
                <div className="border-t border-white/10 p-4 space-y-3">
                  <div className="flex items-center gap-2">
                    <Mail className="w-4 h-4 text-[#FF3B30]" />
                    <a href={`mailto:${msg.email}`} className="text-sm text-[#FF3B30]">{msg.email}</a>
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
