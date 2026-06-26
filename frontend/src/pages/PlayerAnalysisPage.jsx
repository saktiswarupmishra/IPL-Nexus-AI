import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell, RadarChart, PolarGrid, PolarAngleAxis, Radar } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6'];

export default function PlayerAnalysisPage() {
  const [data, setData] = useState(null);
  const [search, setSearch] = useState('');
  const [selectedPlayer, setSelectedPlayer] = useState(null);
  const [playerDetail, setPlayerDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsAPI.players().then(res => { setData(res.data); setLoading(false); });
  }, []);

  const loadPlayer = async (name) => {
    setSelectedPlayer(name);
    const res = await analyticsAPI.playerDetail(name);
    setPlayerDetail(res.data);
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading players...</div>;

  const batsmen = (data?.top_batsmen || []).filter(b => !search || b._id.toLowerCase().includes(search.toLowerCase()));
  const bowlers = (data?.top_bowlers || []).filter(b => !search || b._id.toLowerCase().includes(search.toLowerCase()));

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Player Analysis</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1rem' }}>Top performers and individual player deep-dive</p>

      {/* Search */}
      <input
        placeholder="Search players..."
        value={search}
        onChange={e => setSearch(e.target.value)}
        style={{
          width: '100%', maxWidth: 400, padding: '10px 16px', borderRadius: 10,
          border: '1px solid var(--border-color)', background: 'var(--bg-card)',
          color: 'var(--text-primary)', fontSize: '0.85rem', marginBottom: '1.5rem', outline: 'none',
        }}
      />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(450px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Top Batsmen */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Top Run Scorers</h3>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={batsmen.slice(0, 10).map(b => ({ name: b._id, runs: b.total_runs }))} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis type="number" stroke="var(--text-muted)" fontSize={12} />
              <YAxis type="category" dataKey="name" width={120} stroke="var(--text-muted)" fontSize={11} />
              <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
              <Bar dataKey="runs" fill="#f59e0b" radius={[0, 6, 6, 0]} onClick={(d) => loadPlayer(d.name)} style={{ cursor: 'pointer' }} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top Bowlers */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Top Wicket Takers</h3>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={bowlers.slice(0, 10).map(b => ({ name: b._id, wickets: b.wickets }))} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis type="number" stroke="var(--text-muted)" fontSize={12} />
              <YAxis type="category" dataKey="name" width={120} stroke="var(--text-muted)" fontSize={11} />
              <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
              <Bar dataKey="wickets" fill="#ef4444" radius={[0, 6, 6, 0]} onClick={(d) => loadPlayer(d.name)} style={{ cursor: 'pointer' }} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Player Detail */}
      {playerDetail && (
        <div className="chart-container animate-fade-in">
          <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '1rem' }}>{playerDetail.name}</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Matches</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>{playerDetail.matches}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Runs</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#f59e0b' }}>{playerDetail.batting?.runs?.toLocaleString()}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Strike Rate</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#6366f1' }}>{playerDetail.batting?.strike_rate}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Wickets</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#ef4444' }}>{playerDetail.bowling?.wickets}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>4s / 6s</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#10b981' }}>{playerDetail.batting?.fours} / {playerDetail.batting?.sixes}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>PoM Awards</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#ec4899' }}>{playerDetail.pom_awards}</h3></div>
          </div>

          {/* Radar Chart */}
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={[
              { stat: 'Runs', value: Math.min(100, (playerDetail.batting?.runs || 0) / 50) },
              { stat: 'SR', value: Math.min(100, playerDetail.batting?.strike_rate || 0) },
              { stat: 'Average', value: Math.min(100, (playerDetail.batting?.average || 0) * 2) },
              { stat: 'Wickets', value: Math.min(100, (playerDetail.bowling?.wickets || 0) * 5) },
              { stat: '4s+6s', value: Math.min(100, ((playerDetail.batting?.fours || 0) + (playerDetail.batting?.sixes || 0)) / 5) },
            ]}>
              <PolarGrid stroke="var(--border-color)" />
              <PolarAngleAxis dataKey="stat" stroke="var(--text-muted)" fontSize={12} />
              <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.25} strokeWidth={2} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
