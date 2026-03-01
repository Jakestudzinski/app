import { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { Star } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const StarRating = ({ rating }) => (
  <div className="flex gap-0.5">
    {[1, 2, 3, 4, 5].map(i => (
      <Star key={i} className={`w-3.5 h-3.5 ${i <= rating ? 'fill-[#FF9500] text-[#FF9500]' : 'text-[#333]'}`} />
    ))}
  </div>
);

export const ReviewsCarousel = () => {
  const [reviews, setReviews] = useState([]);
  const [avg, setAvg] = useState(0);
  const [totalCount, setTotalCount] = useState(0);
  const scrollRef = useRef(null);

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/reviews`)
      .then(r => r.json())
      .then(d => {
        setReviews(d.reviews || []);
        setAvg(d.averageRating || 0);
        setTotalCount(d.totalCount || 0);
      })
      .catch(() => {});
  }, []);

  // Auto-scroll
  useEffect(() => {
    if (!reviews.length || !scrollRef.current) return;
    const el = scrollRef.current;
    let pos = 0;
    const speed = 0.5;
    let raf;
    const scroll = () => {
      pos += speed;
      if (pos >= el.scrollWidth - el.clientWidth) pos = 0;
      el.scrollLeft = pos;
      raf = requestAnimationFrame(scroll);
    };
    raf = requestAnimationFrame(scroll);
    const pause = () => cancelAnimationFrame(raf);
    const resume = () => { raf = requestAnimationFrame(scroll); };
    el.addEventListener('mouseenter', pause);
    el.addEventListener('mouseleave', resume);
    return () => { cancelAnimationFrame(raf); el.removeEventListener('mouseenter', pause); el.removeEventListener('mouseleave', resume); };
  }, [reviews]);

  if (!reviews.length) return null;

  // Double the reviews for seamless loop
  const displayReviews = [...reviews, ...reviews];

  return (
    <section className="py-14 bg-[#0A0A0A] border-y border-white/5 relative" data-testid="reviews-section">
      <div className="max-w-7xl mx-auto px-4 md:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <p className="text-sm text-[#FF3B30] uppercase tracking-widest mb-2">Verified Reviews</p>
            <h2 className="text-2xl md:text-3xl font-bold text-white">WHAT RESEARCHERS SAY</h2>
          </div>
          {avg > 0 && (
            <div className="bg-[#111] border border-white/10 px-5 py-3 text-center" data-testid="average-rating-badge">
              <p className="text-xs text-[#A1A1AA] uppercase tracking-wider mb-1">Customers Rate Us</p>
              <div className="flex items-center gap-2 justify-center">
                <span className="text-2xl font-bold text-[#FF9500]">{avg}</span>
                <div>
                  <StarRating rating={Math.round(avg)} />
                  <p className="text-[10px] text-[#52525B] mt-0.5">{totalCount} review{totalCount !== 1 ? 's' : ''}</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <div
        ref={scrollRef}
        className="flex gap-4 overflow-x-hidden px-4 md:px-8"
        style={{ scrollBehavior: 'auto' }}
      >
        {displayReviews.map((review, i) => (
          <div
            key={`${review.id}-${i}`}
            className="flex-shrink-0 w-[300px] bg-[#0D0D0D] border border-white/[0.06] p-5 hover:border-[#FF3B30]/20 transition-colors"
            data-testid={`review-card-${i}`}
          >
            <div className="flex items-center justify-between mb-3">
              <StarRating rating={review.rating} />
              <span className="text-[10px] text-[#52525B]">{review.createdAt?.slice(0, 10)}</span>
            </div>
            <p className="text-sm text-[#D4D4D8] leading-relaxed mb-3 line-clamp-3">{review.text}</p>
            <div className="flex items-center gap-2 pt-2 border-t border-white/5">
              <div className="w-6 h-6 bg-[#FF3B30]/20 text-[#FF3B30] text-xs font-bold flex items-center justify-center">
                {review.firstName?.[0]}{review.lastName?.[0]}
              </div>
              <span className="text-xs text-[#A1A1AA]">{review.firstName} {review.lastName?.[0]}.</span>
              {review.verifiedPurchase && (
                <span className="bg-[#34C759]/15 text-[#34C759] text-[9px] font-bold uppercase px-1.5 py-0.5 tracking-wider" data-testid="verified-badge">Verified</span>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};
