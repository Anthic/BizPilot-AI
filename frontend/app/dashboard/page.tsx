'use client';

import { useEffect, useState } from 'react';
import { TrendingUp, Clock, AlertTriangle } from 'lucide-react';
import Navbar from '@/components/Navbar';
import apiClient from '@/lib/axios';

interface DashboardStats {
  today_revenue:     number;
  currency:          string;
  pending_payments:  number;
  low_stock_count:   number;
}

function StatWidget({
  icon,
  iconClass,
  label,
  value,
  sub,
  loading,
}: {
  icon: React.ReactNode;
  iconClass: string;
  label: string;
  value: string;
  sub: string;
  loading: boolean;
}) {
  return (
    <div className="widget">
      <div className={`widget-icon ${iconClass}`}>{icon}</div>
      <div className="widget-label">{label}</div>
      {loading ? (
        <>
          <div className="skeleton" style={{ height: 36, width: '60%' }} />
          <div className="skeleton" style={{ height: 14, width: '40%' }} />
        </>
      ) : (
        <>
          <div className="widget-value">{value}</div>
          <div className="widget-sub">{sub}</div>
        </>
      )}
    </div>
  );
}

export default function DashboardPage() {
  const [stats,   setStats]   = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState('');

  useEffect(() => {
    async function fetchStats() {
      try {
        const { data } = await apiClient.get<DashboardStats>('/dashboard/stats');
        setStats(data);
      } catch (err) {
        // Backend may not be running locally — show zeroes gracefully
        console.error('Dashboard stats fetch failed:', err);
        setError('Could not load stats. Make sure the backend is running.');
        setStats({ today_revenue: 0, currency: 'BDT', pending_payments: 0, low_stock_count: 0 });
      } finally {
        setLoading(false);
      }
    }
    fetchStats();
  }, []);

  function formatCurrency(amount: number, currencyCode?: string): string {
    const code = (currencyCode || 'BDT').toUpperCase();
    const symbols: Record<string, string> = {
      BDT: '৳',
      USD: '$',
      EUR: '€',
      GBP: '£',
      INR: '₹',
    };
    const symbol = symbols[code] ?? `${code} `;
    return `${symbol}${amount.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 2 })}`;
  }

  return (
    <>
      <Navbar />
      <div className="page-container">
        <div className="page-header">
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Live overview of your business today</p>
        </div>

        {error && (
          <div className="alert-error" style={{ marginBottom: 24 }}>
            {error}
          </div>
        )}

        <div className="widgets-grid">
          <StatWidget
            icon={<TrendingUp size={20} />}
            iconClass="indigo"
            label="Today's Total Sales"
            value={stats ? formatCurrency(stats.today_revenue, stats.currency) : '—'}
            sub="Revenue collected today"
            loading={loading}
          />
          <StatWidget
            icon={<Clock size={20} />}
            iconClass="amber"
            label="Pending Payments"
            value={stats ? String(stats.pending_payments) : '—'}
            sub="Awaiting payment confirmation"
            loading={loading}
          />
          <StatWidget
            icon={<AlertTriangle size={20} />}
            iconClass="emerald"
            label="Low Stock Items"
            value={stats ? String(stats.low_stock_count) : '—'}
            sub="Products below reorder level"
            loading={loading}
          />
        </div>

        {/* Quick-action hint */}
        <div className="card" style={{ marginTop: 8 }}>
          <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
            💬 Go to <strong>AI Chat</strong> to ask &quot;How are my sales today?&quot; and get a live answer,
            or visit <strong>Import</strong> to upload your sales CSV.
          </p>
        </div>
      </div>
    </>
  );
}
