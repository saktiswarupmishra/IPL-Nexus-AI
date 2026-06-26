import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell, LineChart, Line, Legend } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899'];

export default function TossImpactPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { analyticsAPI.tossImpact().then(r => { setData(r.data); setLoading(false); }); }, []);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading toss analysis...</div>;
  if (!data) return null;

  const overallPie = [
    { name: 'Toss Winner Won', value: data.overall.toss_winner_match_wins },
    { name: 'Toss Winner Lost', value: data.overall.total_matches - data.overall.toss_winner_match_wins },
  ];

  const decisionData = [
    { decision: 'Bat First', total: data.by_decision.bat_first.total, wins: data.by_decision.bat_first.wins, pct: data.by_decision.bat_first.win_pct },
    { decision: 'Field First', total: data.by_decision.field_first.total, wins: data.by_decision.field_first.wins, pct: data.by_decision.field_first.win_pct },
  ];

  const seasonTrend = (data.by_season || []).map(s => ({
    season: s._id,
    pct: s.total > 0 ? Math.round((s.toss_winner_won / s.total) * 100) : 0,
  }));

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Toss Impact Analysis</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Does winning the toss influence match outcomes?</p>

      {/* Overall Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        <div className="stat-card">
          <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Total Matches</p>
          <h3 style={{ fontSize: '1.75rem', fontWeight: 700 }}>{data.overall.total_matches}</h3>
        </div>
        <div className="stat-card">
          <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Toss Winner Won Match</p>
          <h3 style={{ fontSize: '1.75rem', fontWeight: 700, color: '#10b981' }}>{data.overall.toss_winner_match_wins}</h3>
        </div>
        <div className="stat-card">
          <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Toss Win Advantage</p>
          <h3 style={{ fontSize: '1.75rem', fontWeight: 700, color: '#6366f1' }}>{data.overall.toss_win_percentage}%</h3>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Pie Chart */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Toss Winner Match Outcome</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={overallPie} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(1)}%`} fontSize={11}>
                <Cell fill="#10b981" /><Cell fill="#ef4444" />
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Decision Analysis */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Bat First vs Field First</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={decisionData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis dataKey="decision" stroke="var(--text-muted)" fontSize={12} />
              <YAxis stroke="var(--text-muted)" fontSize={12} />
              <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
              <Legend />
              <Bar dataKey="total" fill="#64748b" name="Times Chosen" radius={[4, 4, 0, 0]} />
              <Bar dataKey="wins" fill="#6366f1" name="Wins" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Season Trend */}
      <div className="chart-container" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Toss Impact Trend by Season</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={seasonTrend}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis dataKey="season" stroke="var(--text-muted)" fontSize={12} />
            <YAxis stroke="var(--text-muted)" fontSize={12} domain={[30, 70]} unit="%" />
            <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
            <Line type="monotone" dataKey="pct" stroke="#f59e0b" strokeWidth={2.5} dot={{ fill: '#f59e0b', r: 4 }} name="Toss Win %" />
            {/* 50% reference line */}
            <Line type="monotone" dataKey={() => 50} stroke="#ef4444" strokeDasharray="5 5" strokeWidth={1} dot={false} name="50% baseline" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Top Venues for Toss Impact */}
      {data.by_venue?.length > 0 && (
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Venues Where Toss Matters Most</h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--border-color)' }}>
                  <th style={{ textAlign: 'left', padding: '10px 12px', color: 'var(--text-muted)', fontWeight: 600 }}>Venue</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)', fontWeight: 600 }}>Matches</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)', fontWeight: 600 }}>Toss Winner Won</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)', fontWeight: 600 }}>Impact %</th>
                </tr>
              </thead>
              <tbody>
                {data.by_venue.map((v, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid var(--border-color)' }}>
                    <td style={{ padding: '10px 12px' }}>{v._id}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px' }}>{v.total}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px' }}>{v.toss_winner_won}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px', fontWeight: 600, color: v.toss_win_pct > 55 ? '#10b981' : v.toss_win_pct < 45 ? '#ef4444' : 'var(--text-primary)' }}>
                      {Math.round(v.toss_win_pct)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
