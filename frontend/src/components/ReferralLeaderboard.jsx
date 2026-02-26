import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Trophy } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const rankStyles = [
  { color: '#FFD700', label: '1st', bg: 'from-[#FFD700]/15 to-[#FF9500]/5', border: 'border-[#FFD700]/30' },
  { color: '#C0C0C0', label: '2nd', bg: 'from-[#C0C0C0]/10 to-transparent', border: 'border-[#C0C0C0]/20' },
  { color: '#CD7F32', label: '3rd', bg: 'from-[#CD7F32]/10 to-transparent', border: 'border-[#CD7F32]/20' },
];

export const ReferralLeaderboard = () => {
  const [data, setData] = useState({ leaderboard: [], cycle: null });

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/referral-leaderboard`)
      .then(r => r.ok ? r.json() : { leaderboard: [], cycle: null })
      .then(setData)
      .catch(() => {});
  }, []);

  if (!data.leaderboard || data.leaderboard.length === 0) return null;

  return (
    <section className="py-16 bg-[#0A0A0A] border-y border-white/5" data-testid="referral-leaderboard">
      <div className="max-w-3xl mx-auto px-4 md:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-8"
        >
          <div className="inline-flex items-center gap-2 mb-3">
            <Trophy className="w-5 h-5 text-[#FFD700]" />
            <span className="text-xs text-[#FFD700] uppercase tracking-widest font-bold">Referral Contest</span>
          </div>
          <h2 className="text-2xl md:text-3xl font-bold text-white mb-2">TOP REFERRERS</h2>
          {data.cycle && (
            <p className="text-xs text-[#52525B]">
              {data.cycle.daysRemaining} days left in cycle | Winner gets a free vial
            </p>
          )}
        </motion.div>

        <div className="space-y-3">
          {data.leaderboard.map((entry, i) => {
            const style = rankStyles[i] || rankStyles[2];
            return (
              <motion.div
                key={entry.rank}
                initial={{ opacity: 0, x: -20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                className={`bg-gradient-to-r ${style.bg} border ${style.border} p-4 flex items-center justify-between`}
                data-testid={`leaderboard-rank-${entry.rank}`}
              >
                <div className="flex items-center gap-4">
                  <span
                    className="w-8 h-8 flex items-center justify-center text-sm font-bold"
                    style={{ color: style.color, backgroundColor: `${style.color}20` }}
                  >
                    {entry.rank}
                  </span>
                  <div>
                    <p className="text-sm font-semibold text-white">{entry.email}</p>
                    <p className="text-[10px] text-[#52525B] capitalize">{entry.platform}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold" style={{ color: style.color }}>{entry.buys}</p>
                  <p className="text-[10px] text-[#52525B]">referral buys</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
};
