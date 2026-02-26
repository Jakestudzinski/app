import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Star, ToggleLeft, ToggleRight, Trash2, Pause, Play, RefreshCw } from 'lucide-react';
import { Button } from '../../components/ui/button';

export default function AdminReviewsPage() {
  const { token } = useAdminAuth();
  const [reviews, setReviews] = useState([]);
  const [displayEnabled, setDisplayEnabled] = useState(true);
  const [avg, setAvg] = useState(0);
  const [loading, setLoading] = useState(true);
  const API = process.env.REACT_APP_BACKEND_URL;
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/api/admin/reviews`, { headers });
      const d = await res.json();
      setReviews(d.reviews || []);
      setDisplayEnabled(d.displayEnabled);
      setAvg(d.averageRating || 0);
    } catch (e) { console.error(e); }
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [token]);

  const toggleDisplay = async () => {
    const newVal = !displayEnabled;
    await fetch(`${API}/api/admin/reviews/toggle-display`, {
      method: 'POST', headers,
      body: JSON.stringify({ enabled: newVal }),
    });
    setDisplayEnabled(newVal);
  };

  const toggleReview = async (id) => {
    await fetch(`${API}/api/admin/reviews/${id}/toggle`, { method: 'PATCH', headers });
    fetchData();
  };

  const deleteReview = async (id) => {
    if (!window.confirm('Delete this review permanently?')) return;
    await fetch(`${API}/api/admin/reviews/${id}`, { method: 'DELETE', headers });
    fetchData();
  };

  const stats = {
    total: reviews.length,
    active: reviews.filter(r => r.status === 'active').length,
    paused: reviews.filter(r => r.status === 'paused').length,
    displayed: reviews.filter(r => r.status === 'active' && r.rating >= 3).length,
  };

  return (
    <div data-testid="admin-reviews-page">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Customer Reviews</h1>
          <p className="text-sm text-[#A1A1AA] mt-1">
            {displayEnabled ? <span className="text-[#34C759]">Displaying on site</span> : <span className="text-[#FF3B30]">Hidden from site</span>}
            {' '} | Avg: {avg}/5 | {stats.displayed} shown
          </p>
        </div>
        <Button variant="ghost" size="sm" onClick={fetchData} className="text-[#A1A1AA]">
          <RefreshCw className="w-4 h-4" />
        </Button>
      </div>

      {/* Global toggle */}
      <div className="bg-[#0A0A0A] border border-white/10 p-4 mb-6 flex items-center justify-between">
        <button onClick={toggleDisplay} className="flex items-center gap-2" data-testid="toggle-reviews-display">
          {displayEnabled
            ? <ToggleRight className="w-8 h-8 text-[#34C759]" />
            : <ToggleLeft className="w-8 h-8 text-[#52525B]" />
          }
          <span className="text-sm font-semibold text-white">{displayEnabled ? 'Reviews Visible on Site' : 'Reviews Hidden from Site'}</span>
        </button>
        <p className="text-xs text-[#52525B]">Only 3+ star active reviews are shown publicly</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total', value: stats.total, color: '#FF3B30' },
          { label: 'Active', value: stats.active, color: '#34C759' },
          { label: 'Paused', value: stats.paused, color: '#FF9500' },
          { label: 'Displayed', value: stats.displayed, color: '#007AFF' },
        ].map(s => (
          <div key={s.label} className="bg-[#0A0A0A] border border-white/10 p-4">
            <p className="text-xl font-bold text-white">{s.value}</p>
            <p className="text-xs" style={{ color: s.color }}>{s.label}</p>
          </div>
        ))}
      </div>

      {loading ? (
        <p className="text-[#A1A1AA]">Loading...</p>
      ) : reviews.length === 0 ? (
        <p className="text-[#A1A1AA]">No reviews yet.</p>
      ) : (
        <div className="space-y-2">
          {reviews.map(review => (
            <div key={review.id} className="bg-[#0A0A0A] border border-white/10 p-4" data-testid={`admin-review-${review.id}`}>
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-3">
                  <div className="flex gap-0.5">
                    {[1,2,3,4,5].map(i => (
                      <Star key={i} className={`w-3.5 h-3.5 ${i <= review.rating ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
                    ))}
                  </div>
                  <span className={`px-2 py-0.5 text-[10px] font-bold uppercase ${
                    review.status === 'active' ? 'bg-[#34C759]/20 text-[#34C759]' : 'bg-[#FF9500]/20 text-[#FF9500]'
                  }`}>{review.status}</span>
                  {review.rating < 3 && <span className="text-[10px] text-[#FF3B30]">Below 3 — hidden</span>}
                </div>
                <div className="flex items-center gap-2">
                  <button onClick={() => toggleReview(review.id)} className="p-1.5 text-[#A1A1AA] hover:text-white" data-testid={`toggle-review-${review.id}`}>
                    {review.status === 'active' ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                  </button>
                  <button onClick={() => deleteReview(review.id)} className="p-1.5 text-[#52525B] hover:text-[#FF3B30]" data-testid={`delete-review-${review.id}`}>
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
              <p className="text-sm text-[#D4D4D8] mb-2">{review.text}</p>
              <div className="flex items-center justify-between text-xs text-[#52525B]">
                <span>{review.firstName} {review.lastName} ({review.email})</span>
                <span>{review.createdAt?.slice(0, 10)}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
