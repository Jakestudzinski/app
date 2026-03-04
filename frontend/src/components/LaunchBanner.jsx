import { useState, useEffect } from 'react';
import { Flame, Clock } from 'lucide-react';

const LAUNCH_DATE = new Date('2026-03-06T00:00:00');
const EXPIRY_DATE = new Date('2026-03-26T23:59:59');

function getTimeLeft() {
  const diff = LAUNCH_DATE - new Date();
  if (diff <= 0) return { days: 0, hours: 0, minutes: 0, seconds: 0, launched: true };
  return {
    days: Math.floor(diff / 86400000),
    hours: Math.floor((diff % 86400000) / 3600000),
    minutes: Math.floor((diff % 3600000) / 60000),
    seconds: Math.floor((diff % 60000) / 1000),
    launched: false,
  };
}

export const LaunchBanner = () => {
  const [timeLeft, setTimeLeft] = useState(getTimeLeft());

  useEffect(() => {
    const id = setInterval(() => setTimeLeft(getTimeLeft()), 1000);
    return () => clearInterval(id);
  }, []);

  if (new Date() > EXPIRY_DATE) return null;

  const Unit = ({ value, label }) => (
    <div className="flex flex-col items-center min-w-[52px]">
      <span className="text-2xl sm:text-3xl font-black text-white tabular-nums leading-none tracking-tight">
        {String(value).padStart(2, '0')}
      </span>
      <span className="text-[9px] uppercase tracking-[0.2em] text-[#FF9500] mt-1">{label}</span>
    </div>
  );

  return (
    <div
      className="relative overflow-hidden border-b border-[#FF3B30]/20"
      style={{ background: 'linear-gradient(135deg, #0A0A0A 0%, #1a0a00 50%, #0A0A0A 100%)' }}
      data-testid="launch-banner"
    >
      <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-[#FF3B30] to-transparent animate-pulse" />

      <div className="max-w-6xl mx-auto px-4 py-4 sm:py-5 flex flex-col sm:flex-row items-center justify-center gap-4 sm:gap-8">
        <div className="flex items-center gap-3 text-center sm:text-left">
          <Flame className="w-5 h-5 text-[#FF3B30] flex-shrink-0 hidden sm:block" />
          <div>
            <p className="text-xs sm:text-sm font-bold text-white">
              {timeLeft.launched ? (
                <>We're Live! <span className="text-[#34C759]">Grand Opening</span></>
              ) : (
                <>Launch Date: <span className="text-[#FF3B30]">Friday, March 6th</span></>
              )}
            </p>
            <p className="text-[10px] sm:text-xs text-[#A1A1AA]">
              {timeLeft.launched
                ? 'Check out our grand opening promotions!'
                : 'Keep an eye out for great promotions!'}
            </p>
            {timeLeft.launched && (
              <p className="text-[9px] sm:text-[10px] text-[#FF9500] mt-0.5 font-semibold animate-pulse">
                Sale prices are good for the first 2 days after launch! Don't worry — prices will still stay very affordable.
              </p>
            )}
          </div>
        </div>

        {!timeLeft.launched ? (
          <div className="flex items-center gap-2 sm:gap-3">
            <Clock className="w-4 h-4 text-[#FF9500] flex-shrink-0 hidden sm:block" />
            <div className="flex items-center gap-1.5 sm:gap-3">
              <Unit value={timeLeft.days} label="Days" />
              <span className="text-[#FF3B30] text-lg font-bold mt-[-8px]">:</span>
              <Unit value={timeLeft.hours} label="Hrs" />
              <span className="text-[#FF3B30] text-lg font-bold mt-[-8px]">:</span>
              <Unit value={timeLeft.minutes} label="Min" />
              <span className="text-[#FF3B30] text-lg font-bold mt-[-8px]">:</span>
              <Unit value={timeLeft.seconds} label="Sec" />
            </div>
          </div>
        ) : (
          <div className="bg-[#34C759]/10 border border-[#34C759]/30 px-4 py-1.5">
            <span className="text-sm font-bold text-[#34C759] tracking-wide">NOW OPEN</span>
          </div>
        )}
      </div>

      <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-[#FF9500]/40 to-transparent" />
    </div>
  );
};
