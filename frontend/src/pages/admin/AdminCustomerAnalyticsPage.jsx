import { useState, useEffect } from 'react';
import { useAdminAuth } from '../../context/AdminAuthContext';
import { Users, DollarSign, TrendingUp, BarChart3, Repeat, UserPlus, Crown, ShoppingCart } from 'lucide-react';

const API = process.env.REACT_APP_BACKEND_URL;

const KPI = ({ icon: Icon, color, label, value, sub }) => (
  <div className="bg-[#1C1C1E] border border-white/5 p-5">
    <div className="flex items-center gap-2 mb-2">
      <div className="w-7 h-7 flex items-center justify-center" style={{ backgroundColor: `${color}15` }}>
        <Icon className="w-3.5 h-3.5" style={{ color }} />
      </div>
      <span className="text-[10px] text-[#52525B] uppercase tracking-wider">{label}</span>
    </div>
    <p className="text-2xl font-black text-white">{value}</p>
    {sub && <p className="text-[10px] text-[#52525B] mt-0.5">{sub}</p>}
  </div>
);

export default function AdminCustomerAnalyticsPage() {
  const { token } = useAdminAuth();
  const [data, setData] = useState(null);
  const headers = { Authorization: `Bearer ${token}` };

  useEffect(() => {
    fetch(`${API}/api/admin/customer-analytics`, { headers })
      .then(r => r.json())
      .then(setData)
      .catch(() => {});
  }, []);

  if (!data) return (
    <div className="flex items-center justify-center py-20">
      <div className="w-6 h-6 border-2 border-[#FF3B30] border-t-transparent rounded-full animate-spin" />
    </div>
  );

  const tierEntries = Object.entries(data.tierDistribution || {});
  const totalInTiers = tierEntries.reduce((s, [, v]) => s + v.count, 0) || 1;

  return (
    <div className="space-y-6" data-testid="admin-customer-analytics-page">
      <div>
        <h1 className="text-lg font-black text-white tracking-tight flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-[#FF3B30]" /> Customer Analytics
        </h1>
        <p className="text-[10px] text-[#52525B]">Lifetime value, segments, and trends</p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <KPI icon={Users} color="#007AFF" label="Total Customers" value={data.totalCustomers.toLocaleString()} sub={`${data.customersWithOrders} with orders`} />
        <KPI icon={DollarSign} color="#34C759" label="Avg. CLV" value={`$${data.avgCLV.toFixed(2)}`} sub="customer lifetime value" />
        <KPI icon={ShoppingCart} color="#FF9500" label="Avg. AOV" value={`$${data.avgAOV.toFixed(2)}`} sub="average order value" />
        <KPI icon={Repeat} color="#AF52DE" label="Repeat Rate" value={`${data.repeatRate}%`} sub={`${data.newCustomers30d} new / ${data.returningCustomers30d} returning (30d)`} />
      </div>

      {/* Tier Distribution */}
      <div className="bg-[#1C1C1E] border border-white/5 p-5">
        <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-4 flex items-center gap-2">
          <Crown className="w-3.5 h-3.5 text-[#FFD700]" /> Loyalty Tier Distribution
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-4">
          {tierEntries.map(([name, info]) => (
            <div key={name} className="bg-[#0A0A0A] border border-white/5 p-4 text-center" style={{ borderColor: `${info.color}30` }}>
              <p className="text-2xl font-black text-white">{info.count}</p>
              <p className="text-xs font-bold mt-1" style={{ color: info.color }}>{name}</p>
              <p className="text-[10px] text-[#52525B]">{((info.count / totalInTiers) * 100).toFixed(1)}%</p>
            </div>
          ))}
        </div>
        {/* Bar chart visualization */}
        <div className="flex items-end gap-1 h-8">
          {tierEntries.map(([name, info]) => {
            const pct = (info.count / totalInTiers) * 100;
            return (
              <div key={name} className="flex-1 relative group" style={{ height: `${Math.max(pct, 4)}%`, backgroundColor: info.color, minHeight: '4px' }}>
                <div className="absolute -top-5 left-1/2 -translate-x-1/2 text-[8px] text-[#A1A1AA] opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                  {name}: {info.count}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* New Customers Trend */}
      {data.dailyNewCustomers?.length > 0 && (
        <div className="bg-[#1C1C1E] border border-white/5 p-5">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-4 flex items-center gap-2">
            <UserPlus className="w-3.5 h-3.5 text-[#34C759]" /> New Customers (Last 30 Days)
          </h3>
          <div className="flex items-end gap-1 h-24">
            {data.dailyNewCustomers.map(d => {
              const max = Math.max(...data.dailyNewCustomers.map(x => x.count), 1);
              const pct = (d.count / max) * 100;
              return (
                <div key={d.date} className="flex-1 relative group">
                  <div className="bg-[#34C759]/70 hover:bg-[#34C759] transition-colors" style={{ height: `${Math.max(pct, 3)}%`, minHeight: '2px' }} />
                  <div className="absolute -top-5 left-1/2 -translate-x-1/2 text-[8px] text-[#A1A1AA] opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                    {d.date.slice(5)}: {d.count}
                  </div>
                </div>
              );
            })}
          </div>
          <div className="flex justify-between mt-1">
            <span className="text-[8px] text-[#52525B]">{data.dailyNewCustomers[0]?.date?.slice(5)}</span>
            <span className="text-[8px] text-[#52525B]">{data.dailyNewCustomers[data.dailyNewCustomers.length - 1]?.date?.slice(5)}</span>
          </div>
        </div>
      )}

      {/* Top Customers Table */}
      <div className="bg-[#1C1C1E] border border-white/5 p-5">
        <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-4 flex items-center gap-2">
          <TrendingUp className="w-3.5 h-3.5 text-[#FF3B30]" /> Top Customers by Revenue
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-[10px] text-[#52525B] uppercase tracking-wider border-b border-white/5">
                <th className="text-left py-2 px-2">#</th>
                <th className="text-left py-2 px-2">Customer</th>
                <th className="text-left py-2 px-2">Tier</th>
                <th className="text-right py-2 px-2">Orders</th>
                <th className="text-right py-2 px-2">Revenue</th>
                <th className="text-right py-2 px-2">Points</th>
                <th className="text-right py-2 px-2">Lifetime Pts</th>
                <th className="text-right py-2 px-2">Last Order</th>
              </tr>
            </thead>
            <tbody>
              {data.topCustomers.map((c, i) => (
                <tr key={c.email} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                  <td className="py-2.5 px-2 text-[#52525B]">{i + 1}</td>
                  <td className="py-2.5 px-2">
                    <p className="text-white font-bold">{c.name || 'N/A'}</p>
                    <p className="text-[10px] text-[#52525B]">{c.email}</p>
                  </td>
                  <td className="py-2.5 px-2">
                    <span className="text-[10px] font-bold px-2 py-0.5" style={{ color: c.tierColor, backgroundColor: `${c.tierColor}15` }}>
                      {c.tier}
                    </span>
                  </td>
                  <td className="py-2.5 px-2 text-right text-white">{c.orderCount}</td>
                  <td className="py-2.5 px-2 text-right text-[#34C759] font-bold">${c.totalSpent.toFixed(2)}</td>
                  <td className="py-2.5 px-2 text-right text-[#FFD700]">{c.loyaltyPoints.toLocaleString()}</td>
                  <td className="py-2.5 px-2 text-right text-[#FF9500]" data-testid={`lifetime-pts-${i}`}>{(c.lifetimePoints || c.loyaltyPoints || 0).toLocaleString()}</td>
                  <td className="py-2.5 px-2 text-right text-[#52525B]">{c.lastOrder?.slice(0, 10)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {data.topCustomers.length === 0 && (
          <p className="text-center text-xs text-[#52525B] py-8">No customer data yet.</p>
        )}
      </div>
    </div>
  );
}
