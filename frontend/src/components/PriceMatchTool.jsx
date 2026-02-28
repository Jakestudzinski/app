import { useState, useEffect } from 'react';
import { Search, Check, AlertTriangle, ArrowDown, Crown, Loader2, Clock, Send } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';

const PriceMatchTool = ({ product, customerTier, token, onPriceMatched, totalMatches = 0 }) => {
  const [url, setUrl] = useState('');
  const [claimedPrice, setClaimedPrice] = useState('');
  const [isBulk, setIsBulk] = useState(false);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [showManual, setShowManual] = useState(false);
  const [manualSubmitted, setManualSubmitted] = useState(false);
  const API = process.env.REACT_APP_BACKEND_URL;

  const isEligible = customerTier && ['Gold', 'Platinum'].includes(customerTier.name);

  const hasBulk = product.bulkPrice && product.purchaseType !== 'single-only';

  const handleCheck = async () => {
    if (!url.trim()) return;
    setLoading(true);
    setResult(null);
    setError('');
    setShowManual(false);

    try {
      const res = await fetch(`${API}/api/price-match/check`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ url: url.trim(), productId: product.id, isBulk }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        setError(data.detail || 'Something went wrong. Please try again.');
        setShowManual(true);
        setLoading(false);
        return;
      }

      const data = await res.json();
      if (data.success) {
        setResult(data);
        if (onPriceMatched) onPriceMatched(product.id, data.matchedPrice, data.matchId);
      } else if (data.belowFloor) {
        setResult({ ...data, type: 'below_floor' });
      } else {
        setError(data.error || 'Could not verify the price on that page.');
        setShowManual(true);
      }
    } catch (err) {
      setError('We had trouble verifying that URL automatically.');
      setShowManual(true);
    }
    setLoading(false);
  };

  const handleManualSubmit = async () => {
    if (!url.trim() || !claimedPrice) return;
    setSubmitting(true);
    try {
      const res = await fetch(`${API}/api/price-match/manual-request`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          url: url.trim(),
          productId: product.id,
          claimedPrice: parseFloat(claimedPrice),
          isBulk,
        }),
      });
      const data = await res.json();
      if (res.ok && data.success) {
        setManualSubmitted(true);
        setError('');
        setShowManual(false);
      } else {
        setError(data.detail || data.error || 'Failed to submit request');
      }
    } catch {
      setError('Failed to submit request. Please try again.');
    }
    setSubmitting(false);
  };

  // Not eligible
  if (!isEligible) {
    return (
      <div className="mt-4 border border-[#FFD700]/20 bg-[#FFD700]/5 p-4" data-testid="price-match-teaser">
        <div className="flex items-center gap-2 mb-2">
          <Crown className="w-4 h-4 text-[#FFD700]" />
          <span className="text-xs font-bold text-[#FFD700] uppercase tracking-wider">Price Match Guarantee</span>
        </div>
        <p className="text-xs text-[#A1A1AA] leading-relaxed">
          Gold & Platinum members get access to our exclusive <strong className="text-white">Price Match Tool</strong> — we'll beat any competitor's price by $1! Earn more reward points to unlock this perk.
        </p>
        {totalMatches > 0 && (
          <p className="text-[9px] text-[#52525B] mt-2">{totalMatches} price match{totalMatches !== 1 ? 'es' : ''} completed on our site</p>
        )}
      </div>
    );
  }

  return (
    <div className="mt-4 border border-[#FFD700]/30 bg-gradient-to-b from-[#FFD700]/10 to-transparent p-4" data-testid="price-match-tool">
      <div className="flex items-center gap-2 mb-3">
        <Crown className="w-4 h-4 text-[#FFD700]" />
        <span className="text-xs font-bold text-[#FFD700] uppercase tracking-wider">
          {customerTier.name} Member Price Match
        </span>
      </div>

      {!result?.success && !manualSubmitted && (
        <>
          <p className="text-xs text-[#A1A1AA] mb-3">
            Found a lower price? Paste the competitor's product URL and we'll beat it by $1.
          </p>
          <div className="flex gap-2">
            <Input
              value={url}
              onChange={e => { setUrl(e.target.value); setError(''); setShowManual(false); }}
              placeholder="https://competitor.com/product..."
              className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-9 flex-1"
              onKeyDown={e => e.key === 'Enter' && handleCheck()}
              data-testid="price-match-url-input"
            />
            <Button
              onClick={handleCheck}
              disabled={loading || !url.trim()}
              className="bg-[#FFD700] hover:bg-[#E6C200] text-black rounded-none h-9 px-4 text-xs font-bold"
              data-testid="price-match-check-btn"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <><Search className="w-3.5 h-3.5 mr-1" /> Match</>}
            </Button>
          </div>
          {hasBulk && (
            <label className="flex items-center gap-2 mt-2 cursor-pointer" data-testid="price-match-bulk-toggle">
              <input
                type="checkbox"
                checked={isBulk}
                onChange={e => setIsBulk(e.target.checked)}
                className="w-3.5 h-3.5 accent-[#FFD700] rounded-none"
              />
              <span className="text-[10px] text-[#A1A1AA]">Apply to <strong className="text-white">bulk pricing</strong> (10-pack)</span>
            </label>
          )}
        </>
      )}

      {error && (
        <div className="mt-3 flex items-start gap-2 bg-[#FF9500]/10 border border-[#FF9500]/20 p-3" data-testid="price-match-error">
          <AlertTriangle className="w-4 h-4 text-[#FF9500] flex-shrink-0 mt-0.5" />
          <p className="text-xs text-[#FF9500]">{error}</p>
        </div>
      )}

      {/* Manual Verification Option */}
      {showManual && !manualSubmitted && (
        <div className="mt-3 bg-[#1C1C1E] border border-white/10 p-4" data-testid="manual-verification-form">
          <div className="flex items-center gap-2 mb-2">
            <Clock className="w-4 h-4 text-[#A1A1AA]" />
            <span className="text-xs font-bold text-white">Request Manual Verification</span>
          </div>
          <p className="text-[10px] text-[#52525B] mb-3">
            Our team will manually verify the competitor's price. Please allow up to 24 hours for a response.
          </p>
          <div className="flex gap-2 items-end">
            <div className="flex-1">
              <label className="text-[9px] text-[#52525B] uppercase mb-1 block">Competitor Price ($)</label>
              <Input
                type="number"
                step="0.01"
                value={claimedPrice}
                onChange={e => setClaimedPrice(e.target.value)}
                placeholder="e.g. 35.00"
                className="bg-[#0A0A0A] border-white/10 rounded-none text-white text-xs h-8"
                data-testid="manual-price-input"
              />
            </div>
            <Button
              onClick={handleManualSubmit}
              disabled={submitting || !claimedPrice || !url.trim()}
              className="bg-white/10 hover:bg-white/20 text-white rounded-none h-8 px-3 text-xs font-bold"
              data-testid="manual-submit-btn"
            >
              {submitting ? <Loader2 className="w-3 h-3 animate-spin" /> : <><Send className="w-3 h-3 mr-1" /> Submit</>}
            </Button>
          </div>
        </div>
      )}

      {/* Manual Submission Confirmed */}
      {manualSubmitted && (
        <div className="mt-3 bg-[#007AFF]/10 border border-[#007AFF]/30 p-4" data-testid="manual-submitted">
          <div className="flex items-center gap-2 mb-2">
            <Clock className="w-4 h-4 text-[#007AFF]" />
            <span className="text-xs font-bold text-[#007AFF]">Request Submitted!</span>
          </div>
          <p className="text-xs text-[#A1A1AA] leading-relaxed">
            Our team will review the competitor's URL and price within <strong className="text-white">24 hours</strong>. 
            You'll receive an email once your request has been reviewed.
          </p>
        </div>
      )}

      {result?.type === 'below_floor' && (
        <div className="mt-3 bg-[#FF9500]/10 border border-[#FF9500]/20 p-4" data-testid="price-match-below-floor">
          <div className="flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-[#FF9500] flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-xs text-[#FF9500] font-bold mb-1">Price Too Low</p>
              <p className="text-xs text-[#A1A1AA] leading-relaxed">{result.message}</p>
            </div>
          </div>
        </div>
      )}

      {result?.success && (
        <div className="mt-3 bg-[#34C759]/10 border border-[#34C759]/30 p-4" data-testid="price-match-success">
          <div className="flex items-center gap-2 mb-3">
            <Check className="w-5 h-5 text-[#34C759]" />
            <span className="text-sm font-bold text-[#34C759]">Price Matched & Beaten!</span>
          </div>
          <div className="grid grid-cols-3 gap-3 text-center">
            <div>
              <p className="text-[10px] text-[#52525B] uppercase">Their Price</p>
              <p className="text-sm font-bold text-[#A1A1AA]">${result.competitorPrice?.toFixed(2)}</p>
            </div>
            <div>
              <ArrowDown className="w-4 h-4 text-[#34C759] mx-auto mb-1" />
              <p className="text-[10px] text-[#34C759] font-bold">-$1.00</p>
            </div>
            <div>
              <p className="text-[10px] text-[#FFD700] uppercase">Your Price</p>
              <p className="text-lg font-black text-[#FFD700]">${result.matchedPrice?.toFixed(2)}</p>
            </div>
          </div>
          <p className="text-[10px] text-[#34C759] mt-2 text-center">
            You save ${result.savings?.toFixed(2)} — valid for 24 hours
          </p>
          <button
            onClick={() => { setResult(null); setUrl(''); }}
            className="text-[10px] text-[#52525B] hover:text-white mt-2 mx-auto block"
          >
            Try another URL
          </button>
        </div>
      )}

      {totalMatches > 0 && (
        <p className="text-[9px] text-[#52525B] mt-3 text-center">{totalMatches} price match{totalMatches !== 1 ? 'es' : ''} completed on our site</p>
      )}
    </div>
  );
};

export default PriceMatchTool;
