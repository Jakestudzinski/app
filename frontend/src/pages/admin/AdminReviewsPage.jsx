import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Star, Eye, EyeOff, Trash2, Shield, ShieldAlert, Edit2, Check, X } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

export default function AdminReviewsPage() {
  const { token } = useAdminAuth();
  const [reviews, setReviews] = useState([]);
  const [displayEnabled, setDisplayEnabled] = useState(true);
  const [avgRating, setAvgRating] = useState(0);
  const [censorId, setCensorId] = useState(null);
  const [censorText, setCensorText] = useState('');

  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };

  const loadReviews = () => {
    fetch(`${API}/api/admin/reviews`, { headers }).then(r => r.json()).then(d => {
      setReviews(d.reviews || []);
      setDisplayEnabled(d.displayEnabled !== false);
      setAvgRating(d.averageRating || 0);
    });
  };
  useEffect(loadReviews, []);

  const toggleReview = async (id) => {
    await fetch(`${API}/api/admin/reviews/${id}/toggle`, { method: 'PATCH', headers });
    loadReviews();
  };

  const deleteReview = async (id) => {
    if (!window.confirm('Permanently delete this review?')) return;
    await fetch(`${API}/api/admin/reviews/${id}`, { method: 'DELETE', headers });
    loadReviews();
  };

  const toggleDisplay = async () => {
    await fetch(`${API}/api/admin/reviews/toggle-display`, {
      method: 'POST', headers, body: JSON.stringify({ enabled: !displayEnabled }),
    });
    setDisplayEnabled(!displayEnabled);
  };

  const censorReview = async (id) => {
    await fetch(`${API}/api/admin/reviews/${id}/censor`, {
      method: 'PATCH', headers,
      body: JSON.stringify({ text: censorText || '[Review removed for inappropriate content]' }),
    });
    setCensorId(null);
    setCensorText('');
    loadReviews();
  };

  const stars = (n) => '★'.repeat(n) + '☆'.repeat(5 - n);

  return (
    <div className="space-y-6" data-testid="admin-reviews-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-lg font-black text-white flex items-center gap-2">
            <Star className="w-5 h-5 text-[#FFD700]" /> Reviews
          </h1>
          <p className="text-[10px] text-[#52525B]">
            {reviews.length} total | Average: {avgRating} ★
          </p>
        </div>
        <Button onClick={toggleDisplay}
          className={`${displayEnabled ? 'bg-[#34C759]' : 'bg-[#FF3B30]'} text-white rounded-none h-9 text-xs font-bold`}
          data-testid="toggle-reviews-display">
          {displayEnabled ? <Eye className="w-4 h-4 mr-1" /> : <EyeOff className="w-4 h-4 mr-1" />}
          {displayEnabled ? 'Visible' : 'Hidden'}
        </Button>
      </div>

      <div className="space-y-2">
        {reviews.map(r => (
          <div key={r.id} className={`bg-[#1C1C1E] border p-4 ${r.status === 'paused' ? 'border-[#FF3B30]/30 opacity-60' : r.censored ? 'border-[#FF9500]/30' : 'border-white/5'}`}
            data-testid={`review-card-${r.id}`}>
            {censorId === r.id ? (
              <div className="space-y-2">
                <p className="text-[10px] text-[#FF9500] uppercase font-bold">Censor Review</p>
                <Input value={censorText} onChange={e => setCensorText(e.target.value)}
                  placeholder="Replacement text (leave blank for default)"
                  className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8" data-testid="censor-text-input" />
                <div className="flex gap-2">
                  <Button onClick={() => censorReview(r.id)} className="bg-[#FF9500] hover:bg-[#E0850A] text-white rounded-none h-7 text-[10px] px-3" data-testid="confirm-censor-btn">
                    <Check className="w-3 h-3 mr-1" /> Censor
                  </Button>
                  <Button onClick={() => { setCensorId(null); setCensorText(''); }} variant="outline" className="border-white/10 text-white rounded-none h-7 text-[10px] px-3">
                    <X className="w-3 h-3 mr-1" /> Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-1">
                    <span className="text-sm text-[#FFD700]">{stars(r.rating)}</span>
                    <span className="text-xs text-white font-bold">{r.firstName} {r.lastName?.charAt(0)}.</span>
                    {r.productName && (
                      <span className="text-[10px] bg-[#FF3B30]/10 text-[#FF3B30] px-2 py-0.5">{r.productName}</span>
                    )}
                    {r.censored && (
                      <span className="text-[10px] bg-[#FF9500]/10 text-[#FF9500] px-2 py-0.5 flex items-center gap-1">
                        <ShieldAlert className="w-3 h-3" /> Censored
                      </span>
                    )}
                    {r.status === 'paused' && (
                      <span className="text-[10px] text-[#FF3B30]">Hidden</span>
                    )}
                  </div>
                  <p className="text-xs text-[#A1A1AA]">{r.text}</p>
                  <p className="text-[10px] text-[#52525B] mt-1">{r.email} | {r.createdAt?.slice(0, 10)}</p>
                </div>
                <div className="flex items-center gap-1 ml-4 flex-shrink-0">
                  <button onClick={() => { setCensorId(r.id); setCensorText(''); }}
                    className="text-[#52525B] hover:text-[#FF9500] transition-colors p-1" title="Censor"
                    data-testid={`censor-review-${r.id}`}>
                    <Shield className="w-4 h-4" />
                  </button>
                  <button onClick={() => toggleReview(r.id)}
                    className="text-[#52525B] hover:text-[#007AFF] transition-colors p-1" title={r.status === 'active' ? 'Hide' : 'Show'}
                    data-testid={`toggle-review-${r.id}`}>
                    {r.status === 'active' ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                  <button onClick={() => deleteReview(r.id)}
                    className="text-[#52525B] hover:text-[#FF3B30] transition-colors p-1" title="Delete"
                    data-testid={`delete-review-${r.id}`}>
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </div>
        ))}
        {reviews.length === 0 && (
          <p className="text-center text-xs text-[#52525B] py-8">No reviews yet.</p>
        )}
      </div>
    </div>
  );
}
