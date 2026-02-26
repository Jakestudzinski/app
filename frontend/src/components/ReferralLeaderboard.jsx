import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Trophy, Copy, Check, ExternalLink } from 'lucide-react';
import { Button } from './ui/button';
import { useCustomerAuth } from '../context/CustomerAuthContext';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const rankStyles = [
  { color: '#FFD700', bg: 'from-[#FFD700]/15 to-[#FF9500]/5', border: 'border-[#FFD700]/30' },
  { color: '#C0C0C0', bg: 'from-[#C0C0C0]/10 to-transparent', border: 'border-[#C0C0C0]/20' },
  { color: '#CD7F32', bg: 'from-[#CD7F32]/10 to-transparent', border: 'border-[#CD7F32]/20' },
];

const TWITTER_ICON = (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>
);

const TIKTOK_ICON = (
  <svg viewBox="0 0 24 24" className="w-4 h-4 fill-current"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-2.88 2.5 2.89 2.89 0 0 1-2.89-2.89 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1v-3.5a6.37 6.37 0 0 0-.79-.05A6.34 6.34 0 0 0 3.15 15a6.34 6.34 0 0 0 6.34 6.34 6.34 6.34 0 0 0 6.34-6.34V8.72a8.19 8.19 0 0 0 4.76 1.52V6.79a4.84 4.84 0 0 1-1-.1z"/></svg>
);

function buildTwitterText(code) {
  const link = code ? `\n\nCheck them out: ${window.location.origin}/r/${code}` : '';
  return `Just found @redpeplabs for my peptide research — 99%+ purity, COAs on every batch, and seriously fast shipping.\n\nIf you run in-vitro studies, these guys are the real deal.${link}\n\n#PeptideResearch #LabLife #RedPepperLabs`;
}

function buildTikTokCaption(code) {
  const link = code ? ` Link in bio or visit ${window.location.origin}/r/${code}` : '';
  return `POV: You finally found a legit peptide supplier for your research. @redpepshop has 99%+ purity with COAs on every single batch — for in-vitro lab use only.${link} #peptideresearch #lablife #research #redpepperlabs`;
}

export const ReferralLeaderboard = () => {
  const [data, setData] = useState({ leaderboard: [], cycle: null });
  const [refCode, setRefCode] = useState('');
  const [tiktokCopied, setTiktokCopied] = useState(false);
  const { token } = useCustomerAuth();

  useEffect(() => {
    fetch(`${BACKEND_URL}/api/referral-leaderboard`)
      .then(r => r.ok ? r.json() : { leaderboard: [], cycle: null })
      .then(setData)
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!token) return;
    fetch(`${BACKEND_URL}/api/auth/referral-code`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(r => r.ok ? r.json() : null)
      .then(d => { if (d?.referralCode) setRefCode(d.referralCode); })
      .catch(() => {});
  }, [token]);

  const shareTwitter = () => {
    const text = encodeURIComponent(buildTwitterText(refCode));
    window.open(`https://twitter.com/intent/tweet?text=${text}`, '_blank', 'width=550,height=420');
  };

  const shareTikTok = () => {
    const caption = buildTikTokCaption(refCode);
    navigator.clipboard.writeText(caption);
    setTiktokCopied(true);
    setTimeout(() => setTiktokCopied(false), 3000);
    // Open TikTok upload after a brief delay
    setTimeout(() => {
      window.open('https://www.tiktok.com/upload', '_blank');
    }, 500);
  };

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
              {data.cycle.daysRemaining} days left in cycle | Winner gets $200 in reward points
            </p>
          )}
        </motion.div>

        <div className="space-y-3 mb-8">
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

        {/* Share Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="bg-[#050505] border border-white/10 p-5"
          data-testid="share-section"
        >
          <p className="text-sm font-bold text-white mb-1 text-center">Want to compete? Share and start earning referrals.</p>
          <p className="text-xs text-[#52525B] mb-4 text-center">
            Post about us, tag us, and climb the leaderboard. Top referrer wins $200 in reward points every 90 days.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Button
              onClick={shareTwitter}
              className="bg-[#0f1419] hover:bg-[#1a2029] text-white rounded-none h-10 px-5 text-sm font-semibold gap-2"
              data-testid="share-twitter-btn"
            >
              {TWITTER_ICON}
              Share on X / Twitter
              <ExternalLink className="w-3 h-3 opacity-50" />
            </Button>
            <Button
              onClick={shareTikTok}
              className="bg-[#111] hover:bg-[#1a1a1a] text-white rounded-none h-10 px-5 text-sm font-semibold gap-2 border border-white/10"
              data-testid="share-tiktok-btn"
            >
              {TIKTOK_ICON}
              {tiktokCopied ? (
                <><Check className="w-3.5 h-3.5 text-[#34C759]" /> Caption Copied!</>
              ) : (
                <>Share on TikTok<Copy className="w-3 h-3 opacity-50" /></>
              )}
            </Button>
          </div>
          {tiktokCopied && (
            <p className="text-[11px] text-[#34C759] text-center mt-2" data-testid="tiktok-copied-msg">
              Caption copied to clipboard — paste it as your TikTok caption!
            </p>
          )}
          {!token && (
            <p className="text-[10px] text-[#FF9500] text-center mt-3">
              Sign in to include your personal referral code in the post
            </p>
          )}
        </motion.div>
      </div>
    </section>
  );
};
