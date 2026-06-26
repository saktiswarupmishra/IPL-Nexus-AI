import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899', '#8b5cf6', '#14b8a6'];

export default function PowerplayPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { analyticsAPI.powerplay().then(r => { setData(r.data); setLoading(false); }); }, []);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading powerplay data...</div>;
  if (!data) return null;

  const teamData = (data.teams || []).map((t, i) => ({
    name: t._id?.length > 14 ? t._id.substring(0, 12) + '..' : t._id,
    avgScore: Math.round(t.avg_pp_score * 10) / 10,
    runRate: Math.round(t.run_rate * 100) / 100,
    fill: COLORS[i % COLORS.length],
  }));

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Powerplay Analysis</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Performance in overs 1-6 across teams and players</p>

      {/* Team PP Scores */}
      <div className="chart-container" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Average Powerplay Score by Team</h3>
        <ResponsiveContainer width="100%" height={350}>
          <BarChart data={teamData}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis dataKey="name" stroke="var(--text-muted)" fontSize={11} angle={-25} textAnchor="end" height={60} />
            <YAxis stroke="var(--text-muted)" fontSize={12} />
            <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
            <Bar dataKey="avgScore" name="Avg PP Score" radius={[6, 6, 0, 0]}>
              {teamData.map((e, i) => <Cell key={i} fill={e.fill} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
        {/* Top PP Batsmen */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Top Powerplay Batsmen</h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--border-color)' }}>
                  <th style={{ textAlign: 'left', padding: '10px 12px', color: 'var(--text-muted)' }}>#</th>
                  <th style={{ textAlign: 'left', padding: '10px 12px', color: 'var(--text-muted)' }}>Player</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)' }}>Runs</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)' }}>SR</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)' }}>4s</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)' }}>6s</th>
                </tr>
              </thead>
              <tbody>
                {(data.top_batsmen || []).slice(0, 10).map((p, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid var(--border-color)' }}>
                    <td style={{ padding: '10px 12px', color: 'var(--text-muted)' }}>{i + 1}</td>
                    <td style={{ padding: '10px 12px', fontWeight: 600 }}>{p._id}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px', color: '#f59e0b', fontWeight: 600 }}>{p.runs}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px', color: '#6366f1' }}>{Math.round(p.strike_rate)}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px' }}>{p.fours}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px' }}>{p.sixes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Top PP Bowlers */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Top Powerplay Bowlers</h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--border-color)' }}>
                  <th style={{ textAlign: 'left', padding: '10px 12px', color: 'var(--text-muted)' }}>#</th>
                  <th style={{ textAlign: 'left', padding: '10px 12px', color: 'var(--text-muted)' }}>Bowler</th>
                  <th style={{ textAlign: 'center', padding: '10px 12px', color: 'var(--text-muted)' }}>Wickets</th>
                </tr>
              </thead>
              <tbody>
                {(data.top_bowlers || []).map((b, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid var(--border-color)' }}>
                    <td style={{ padding: '10px 12px', color: 'var(--text-muted)' }}>{i + 1}</td>
                    <td style={{ padding: '10px 12px', fontWeight: 600 }}>{b._id}</td>
                    <td style={{ textAlign: 'center', padding: '10px 12px', color: '#ef4444', fontWeight: 600 }}>{b.wickets}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
