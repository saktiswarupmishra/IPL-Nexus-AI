import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line, CartesianGrid, Legend } from 'recharts';
import { Trophy, Users, MapPin, Calendar, TrendingUp, Award, Target, Zap } from 'lucide-react';

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899', '#8b5cf6', '#14b8a6', '#f97316', '#06b6d4'];

function StatCard({ icon: Icon, label, value, color, delay = 0 }) {
  return (
    <div className="stat-card animate-fade-in" style={{ animationDelay: `${delay}ms` }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 500, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            {label}
          </p>
          <h3 style={{ fontSize: '1.75rem', fontWeight: 700, marginTop: 4, color: 'var(--text-primary)' }}>
            {value}
          </h3>
        </div>
        <div style={{
          width: 42, height: 42, borderRadius: 12,
          background: `${color}15`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <Icon size={20} color={color} />
        </div>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsAPI.dashboard().then(res => {
      setData(res.data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
      <div style={{ textAlign: 'center' }}>
        <div style={{
          width: 48, height: 48, border: '3px solid var(--border-color)',
          borderTopColor: 'var(--ipl-primary)', borderRadius: '50%',
          animation: 'spin 0.8s linear infinite', margin: '0 auto 1rem',
        }} />
        <p style={{ color: 'var(--text-muted)' }}>Loading dashboard...</p>
        <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      </div>
    </div>
  );

  if (!data) return <p>Failed to load data.</p>;

  const teamWins = (data.team_wins || []).map((t, i) => ({
    name: t._id?.length > 15 ? t._id.substring(0, 12) + '...' : t._id,
    wins: t.wins,
    fill: COLORS[i % COLORS.length],
  }));

  const seasonData = (data.seasons || []).map(s => ({
    season: s._id,
    matches: s.matches,
  }));

  return (
    <div>
      <div style={{ marginBottom: '1.5rem' }}>
        <h1 style={{ fontSize: '1.5rem', fontWeight: 700 }}>Dashboard Overview</h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>IPL Analytics 2008-2025 at a glance</p>
      </div>

      {/* Stat Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        <StatCard icon={Target} label="Total Matches" value={data.total_matches?.toLocaleString()} color="#6366f1" delay={0} />
        <StatCard icon={Calendar} label="Seasons" value={data.total_seasons} color="#f59e0b" delay={100} />
        <StatCard icon={MapPin} label="Venues" value={data.total_venues} color="#10b981" delay={200} />
        <StatCard icon={Users} label="Players" value={data.total_players?.toLocaleString()} color="#3b82f6" delay={300} />
      </div>

      {/* Highlight Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {data.top_run_scorer && (
          <div className="glass-card animate-fade-in" style={{ padding: '1.25rem', animationDelay: '400ms' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
              <TrendingUp size={18} color="#f59e0b" />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>Top Run Scorer</span>
            </div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>{data.top_run_scorer._id}</h3>
            <p style={{ color: 'var(--ipl-accent)', fontWeight: 600 }}>{data.top_run_scorer.total_runs?.toLocaleString()} runs</p>
          </div>
        )}
        {data.top_wicket_taker && (
          <div className="glass-card animate-fade-in" style={{ padding: '1.25rem', animationDelay: '500ms' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
              <Zap size={18} color="#ef4444" />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>Top Wicket Taker</span>
            </div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>{data.top_wicket_taker._id}</h3>
            <p style={{ color: '#ef4444', fontWeight: 600 }}>{data.top_wicket_taker.total_wickets} wickets</p>
          </div>
        )}
        {data.most_pom_awards && (
          <div className="glass-card animate-fade-in" style={{ padding: '1.25rem', animationDelay: '600ms' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
              <Award size={18} color="#6366f1" />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>Most PoM Awards</span>
            </div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>{data.most_pom_awards._id}</h3>
            <p style={{ color: 'var(--ipl-primary)', fontWeight: 600 }}>{data.most_pom_awards.count} awards</p>
          </div>
        )}
      </div>

      {/* Charts */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
        {/* Team Wins Bar Chart */}
        <div className="chart-container animate-fade-in" style={{ animationDelay: '700ms' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Team Wins</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={teamWins} layout="vertical" margin={{ left: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis type="number" stroke="var(--text-muted)" fontSize={12} />
              <YAxis type="category" dataKey="name" width={110} stroke="var(--text-muted)" fontSize={11} />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-card)', border: '1px solid var(--border-color)',
                  borderRadius: 10, fontSize: '0.8rem', color: 'var(--text-primary)',
                }}
              />
              <Bar dataKey="wins" radius={[0, 6, 6, 0]}>
                {teamWins.map((entry, i) => (
                  <Cell key={i} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Season Trend */}
        <div className="chart-container animate-fade-in" style={{ animationDelay: '800ms' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Matches Per Season</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={seasonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis dataKey="season" stroke="var(--text-muted)" fontSize={12} />
              <YAxis stroke="var(--text-muted)" fontSize={12} />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-card)', border: '1px solid var(--border-color)',
                  borderRadius: 10, fontSize: '0.8rem', color: 'var(--text-primary)',
                }}
              />
              <Line type="monotone" dataKey="matches" stroke="#6366f1" strokeWidth={2.5} dot={{ fill: '#6366f1', r: 4 }} activeDot={{ r: 6 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Pie Chart */}
        <div className="chart-container animate-fade-in" style={{ animationDelay: '900ms' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Win Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={teamWins.slice(0, 8)} dataKey="wins" nameKey="name" cx="50%" cy="50%" outerRadius={100} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`} labelLine={false} fontSize={10}>
                {teamWins.slice(0, 8).map((_, i) => (
                  <Cell key={i} fill={COLORS[i]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
