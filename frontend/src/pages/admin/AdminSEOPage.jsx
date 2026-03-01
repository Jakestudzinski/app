import { useState, useEffect } from 'react';
import { Globe, FileText, Shield, Search, Star, ExternalLink, CheckCircle, Tag, Layers, BarChart3, Plus, X } from 'lucide-react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Input } from '../../components/ui/input';
import { Button } from '../../components/ui/button';

const API = process.env.REACT_APP_BACKEND_URL;

export default function AdminSEOPage() {
  const { token } = useAdminAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [newKeyword, setNewKeyword] = useState('');
  const [savingKw, setSavingKw] = useState(false);
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  useEffect(() => {
    fetch(`${API}/api/admin/seo`, { headers })
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex items-center justify-center h-64"><div className="loading-spinner" /></div>;
  if (!data) return <p className="text-[#A1A1AA] text-center py-12">Failed to load SEO data.</p>;

  return (
    <div className="space-y-6" data-testid="admin-seo-page">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">SEO Overview</h1>
          <p className="text-sm text-[#A1A1AA]">Search engine optimization status for {data.domain}</p>
        </div>
        <div className="flex gap-2">
          <a href={data.sitemapUrl} target="_blank" rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-[#1C1C1E] border border-white/10 text-xs text-[#A1A1AA] hover:text-white transition-colors"
            data-testid="sitemap-link">
            <FileText className="w-3 h-3" /> Sitemap
            <ExternalLink className="w-3 h-3" />
          </a>
          <a href={data.robotsUrl} target="_blank" rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-[#1C1C1E] border border-white/10 text-xs text-[#A1A1AA] hover:text-white transition-colors"
            data-testid="robots-link">
            <Shield className="w-3 h-3" /> Robots.txt
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <KPICard icon={Globe} label="Indexed Pages" value={data.indexedPages} color="#34C759" />
        <KPICard icon={Layers} label="JSON-LD Schemas" value={data.schemas.length} color="#FF9500" />
        <KPICard icon={Star} label="Products w/ Reviews" value={data.productsWithReviews} color="#FFD700" />
        <KPICard icon={Tag} label="Target Keywords" value={data.keywords.length} color="#FF3B30" />
      </div>

      {/* Google Verification */}
      <div className="bg-[#0A0A0A] border border-white/10 p-4" data-testid="google-verification">
        <div className="flex items-center gap-2 mb-2">
          <Search className="w-4 h-4 text-[#4285F4]" />
          <h2 className="text-sm font-semibold text-white">Google Search Console</h2>
          <span className="bg-[#34C759]/15 text-[#34C759] text-[9px] font-bold uppercase px-1.5 py-0.5 tracking-wider">Verified</span>
        </div>
        <div className="flex items-center gap-2">
          <code className="text-xs text-[#A1A1AA] bg-[#1C1C1E] px-2 py-1 border border-white/5 flex-1 overflow-x-auto" data-testid="verification-code">
            {data.googleVerification}
          </code>
          <a href="https://search.google.com/search-console" target="_blank" rel="noopener noreferrer"
            className="text-xs text-[#4285F4] hover:underline flex items-center gap-1">
            Open Console <ExternalLink className="w-3 h-3" />
          </a>
        </div>
      </div>

      {/* Indexed Pages Table */}
      <div className="bg-[#0A0A0A] border border-white/10" data-testid="indexed-pages-table">
        <div className="p-4 border-b border-white/10">
          <h2 className="text-sm font-semibold text-white flex items-center gap-2">
            <Globe className="w-4 h-4 text-[#34C759]" />
            Indexed Pages ({data.indexedPages})
          </h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-[10px] text-[#52525B] uppercase tracking-wider border-b border-white/5">
                <th className="text-left p-3">Page</th>
                <th className="text-left p-3">Title</th>
                <th className="text-center p-3">Priority</th>
                <th className="text-center p-3">Frequency</th>
                <th className="text-center p-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {data.pages.map(page => (
                <tr key={page.path} className="border-b border-white/5 hover:bg-white/[0.02]">
                  <td className="p-3">
                    <a href={`${data.domain}${page.path}`} target="_blank" rel="noopener noreferrer"
                      className="text-xs text-[#FF3B30] hover:underline font-mono">
                      {page.path}
                    </a>
                  </td>
                  <td className="p-3 text-xs text-[#D4D4D8] max-w-xs truncate">{page.title}</td>
                  <td className="p-3 text-center">
                    <span className={`text-xs font-bold ${parseFloat(page.priority) >= 0.7 ? 'text-[#34C759]' : parseFloat(page.priority) >= 0.4 ? 'text-[#FF9500]' : 'text-[#52525B]'}`}>
                      {page.priority}
                    </span>
                  </td>
                  <td className="p-3 text-center text-xs text-[#A1A1AA]">{page.changefreq}</td>
                  <td className="p-3 text-center">
                    <span className="inline-flex items-center gap-1 text-[#34C759]">
                      <CheckCircle className="w-3 h-3" />
                      <span className="text-[10px] font-bold uppercase">{page.status}</span>
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* JSON-LD Schemas */}
      <div className="bg-[#0A0A0A] border border-white/10" data-testid="schemas-table">
        <div className="p-4 border-b border-white/10">
          <h2 className="text-sm font-semibold text-white flex items-center gap-2">
            <Layers className="w-4 h-4 text-[#FF9500]" />
            Structured Data (JSON-LD)
          </h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-[10px] text-[#52525B] uppercase tracking-wider border-b border-white/5">
                <th className="text-left p-3">Schema Type</th>
                <th className="text-left p-3">Scope</th>
                <th className="text-center p-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {data.schemas.map(s => (
                <tr key={s.type} className="border-b border-white/5">
                  <td className="p-3 text-xs text-white font-mono">{s.type}</td>
                  <td className="p-3 text-xs text-[#A1A1AA]">{s.scope}</td>
                  <td className="p-3 text-center">
                    <span className="inline-flex items-center gap-1 text-[#34C759]">
                      <CheckCircle className="w-3 h-3" />
                      <span className="text-[10px] font-bold uppercase">{s.status}</span>
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Rich Snippets (Products with Reviews) */}
      {data.richSnippets.length > 0 && (
        <div className="bg-[#0A0A0A] border border-white/10" data-testid="rich-snippets-table">
          <div className="p-4 border-b border-white/10">
            <h2 className="text-sm font-semibold text-white flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-[#FFD700]" />
              Rich Snippet Eligibility (Products with Ratings)
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-[10px] text-[#52525B] uppercase tracking-wider border-b border-white/5">
                  <th className="text-left p-3">Product ID</th>
                  <th className="text-center p-3">Reviews</th>
                  <th className="text-center p-3">Avg Rating</th>
                  <th className="text-center p-3">Rich Snippet</th>
                </tr>
              </thead>
              <tbody>
                {data.richSnippets.map(p => (
                  <tr key={p.productId} className="border-b border-white/5">
                    <td className="p-3 text-xs text-white font-mono">{p.productId}</td>
                    <td className="p-3 text-center text-xs text-[#A1A1AA]">{p.reviewCount}</td>
                    <td className="p-3 text-center">
                      <span className="text-xs font-bold text-[#FF9500] flex items-center justify-center gap-1">
                        <Star className="w-3 h-3 fill-[#FF9500]" /> {p.avgRating}
                      </span>
                    </td>
                    <td className="p-3 text-center">
                      <span className={`text-[10px] font-bold uppercase px-1.5 py-0.5 ${p.reviewCount >= 1 ? 'bg-[#34C759]/15 text-[#34C759]' : 'bg-[#52525B]/15 text-[#52525B]'}`}>
                        {p.reviewCount >= 1 ? 'Eligible' : 'Needs Reviews'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Target Keywords (Editable) */}
      <div className="bg-[#0A0A0A] border border-white/10 p-4" data-testid="keywords-section">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2 mb-3">
          <Tag className="w-4 h-4 text-[#FF3B30]" />
          Target Keywords ({data.keywords.length})
        </h2>
        <div className="flex flex-wrap gap-2 mb-3">
          {data.keywords.map(kw => (
            <span key={kw} className="bg-[#1C1C1E] border border-white/5 text-xs text-[#A1A1AA] px-2 py-1 inline-flex items-center gap-1.5 group">
              {kw}
              <button
                onClick={async () => {
                  const updated = data.keywords.filter(k => k !== kw);
                  setData(d => ({ ...d, keywords: updated }));
                  setSavingKw(true);
                  await fetch(`${API}/api/admin/seo/keywords`, { method: 'PUT', headers, body: JSON.stringify({ keywords: updated }) });
                  setSavingKw(false);
                }}
                className="text-[#52525B] hover:text-[#FF3B30] transition-colors"
                data-testid={`remove-keyword-${kw.replace(/\s+/g, '-')}`}
              >
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
        </div>
        <form onSubmit={async (e) => {
          e.preventDefault();
          const kw = newKeyword.trim();
          if (!kw || data.keywords.includes(kw)) return;
          const updated = [...data.keywords, kw];
          setData(d => ({ ...d, keywords: updated }));
          setNewKeyword('');
          setSavingKw(true);
          await fetch(`${API}/api/admin/seo/keywords`, { method: 'PUT', headers, body: JSON.stringify({ keywords: updated }) });
          setSavingKw(false);
        }} className="flex gap-2">
          <Input
            value={newKeyword}
            onChange={e => setNewKeyword(e.target.value)}
            placeholder="Add keyword..."
            className="bg-[#1C1C1E] border-white/10 rounded-none text-white text-xs h-8 flex-1"
            data-testid="new-keyword-input"
          />
          <Button type="submit" disabled={savingKw || !newKeyword.trim()} className="bg-[#FF3B30] text-white rounded-none h-8 text-xs px-3" data-testid="add-keyword-btn">
            <Plus className="w-3 h-3 mr-1" /> Add
          </Button>
        </form>
      </div>
    </div>
  );
}

function KPICard({ icon: Icon, label, value, color }) {
  return (
    <div className="bg-[#0A0A0A] border border-white/10 p-4">
      <div className="flex items-center gap-2 mb-2">
        <Icon className="w-4 h-4" style={{ color }} />
        <span className="text-[10px] text-[#52525B] uppercase tracking-wider">{label}</span>
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
    </div>
  );
}
