import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Users, Download, Mail } from 'lucide-react';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';

export default function AdminSubscribersPage() {
  const { token } = useAdminAuth();
  const [data, setData] = useState({ total: 0, active: 0, subscribers: [] });
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    fetch(`${API}/api/admin/subscribers`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => r.json())
      .then(setData)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [token, API]);

  const filtered = data.subscribers.filter(s =>
    s.email.toLowerCase().includes(search.toLowerCase())
  );

  const exportCSV = () => {
    const rows = ['Email,Subscribed At,Active'];
    data.subscribers.forEach(s => rows.push(`${s.email},${s.subscribed_at},${s.is_active}`));
    const blob = new Blob([rows.join('\n')], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `subscribers_${new Date().toISOString().slice(0,10)}.csv`;
    a.click();
  };

  return (
    <div data-testid="admin-subscribers-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Newsletter Subscribers</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">{data.active} active of {data.total} total</p>
        </div>
        <Button onClick={exportCSV} variant="outline" className="border-white/10 text-[#A1A1AA] rounded-none" data-testid="export-csv-btn">
          <Download className="w-4 h-4 mr-2" /> Export CSV
        </Button>
      </div>

      <Input
        placeholder="Search emails..."
        value={search}
        onChange={e => setSearch(e.target.value)}
        className="bg-[#1C1C1E] border-white/10 h-10 rounded-none text-white mb-4 max-w-sm"
        data-testid="subscriber-search-input"
      />

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : filtered.length === 0 ? (
        <p className="text-[#A1A1AA]">No subscribers found.</p>
      ) : (
        <div className="bg-[#0A0A0A] border border-white/10 divide-y divide-white/5">
          {filtered.map(s => (
            <div key={s.id || s.email} className="flex items-center justify-between px-4 py-3">
              <div className="flex items-center gap-3">
                <Mail className="w-4 h-4 text-[#FF3B30]" />
                <span className="text-sm text-white">{s.email}</span>
              </div>
              <div className="flex items-center gap-4">
                <span className={`text-[10px] font-bold uppercase px-2 py-0.5 ${s.is_active ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF3B30]/20 text-[#FF3B30]'}`}>
                  {s.is_active ? 'Active' : 'Inactive'}
                </span>
                <span className="text-xs text-[#52525B]">{s.subscribed_at?.slice(0, 10)}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
