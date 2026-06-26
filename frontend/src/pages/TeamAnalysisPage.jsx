import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899', '#8b5cf6', '#14b8a6', '#f97316', '#06b6d4'];

export default function TeamAnalysisPage() {
  const [teams, setTeams] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsAPI.teams().then(res => { setTeams(res.data); setLoading(false); });
  }, []);

  const loadDetail = async (name) => {
    setSelected(name);
    const res = await analyticsAPI.teamDetail(name);
    setDetail(res.data);
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading teams...</div>;

  const chartData = teams.map((t, i) => ({ name: t.team?.length > 12 ? t.team.substring(0, 10) + '..' : t.team, wins: t.wins, pct: t.win_percentage, fill: COLORS[i % COLORS.length] }));

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Team Analysis</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Performance breakdown of all IPL teams</p>

      {/* Team Cards Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {teams.map((t, i) => (
          <div key={t.team} className="stat-card" onClick={() => loadDetail(t.team)}
            style={{ cursor: 'pointer', borderColor: selected === t.team ? 'var(--ipl-primary)' : undefined, animation: `fadeInUp 0.4s ease-out ${i * 50}ms both` }}>
            <h3 style={{ fontSize: '0.9rem', fontWeight: 600, marginBottom: 8 }}>{t.team}</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, fontSize: '0.8rem' }}>
              <div><span style={{ color: 'var(--text-muted)' }}>Played: </span><strong>{t.matches_played}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Wins: </span><strong style={{ color: '#10b981' }}>{t.wins}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Losses: </span><strong style={{ color: '#ef4444' }}>{t.losses}</strong></div>
              <div><span style={{ color: 'var(--text-muted)' }}>Win%: </span><strong style={{ color: '#6366f1' }}>{t.win_percentage}%</strong></div>
            </div>
          </div>
        ))}
      </div>

      {/* Win Percentage Chart */}
      <div className="chart-container" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Win Percentage Comparison</h3>
        <ResponsiveContainer width="100%" height={350}>
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis dataKey="name" stroke="var(--text-muted)" fontSize={11} angle={-30} textAnchor="end" height={60} />
            <YAxis stroke="var(--text-muted)" fontSize={12} />
            <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
            <Bar dataKey="pct" name="Win %" radius={[6, 6, 0, 0]}>
              {chartData.map((e, i) => <Cell key={i} fill={e.fill} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Detail Panel */}
      {detail && (
        <div className="chart-container animate-fade-in">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>{detail.team} - Detailed Analysis</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Matches</p><h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>{detail.matches_played}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Wins</p><h3 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#10b981' }}>{detail.wins}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Win %</p><h3 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#6366f1' }}>{detail.win_percentage}%</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Toss Wins</p><h3 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#f59e0b' }}>{detail.toss_wins}</h3></div>
          </div>

          {detail.season_performance?.length > 0 && (
            <>
              <h4 style={{ fontSize: '0.9rem', fontWeight: 600, marginBottom: '0.75rem' }}>Season Performance</h4>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={detail.season_performance.map(s => ({ season: s._id, wins: s.wins, matches: s.matches }))}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
                  <XAxis dataKey="season" stroke="var(--text-muted)" fontSize={11} />
                  <YAxis stroke="var(--text-muted)" fontSize={12} />
                  <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
                  <Bar dataKey="matches" fill="#64748b" name="Played" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="wins" fill="#6366f1" name="Wins" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </>
          )}
        </div>
      )}
    </div>
  );
}
