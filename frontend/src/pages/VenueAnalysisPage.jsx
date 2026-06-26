import { useState, useEffect } from 'react';
import { analyticsAPI } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

export default function VenueAnalysisPage() {
  const [venues, setVenues] = useState([]);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { analyticsAPI.venues().then(r => { setVenues(r.data.venues || []); setLoading(false); }); }, []);

  const loadVenue = async (name) => {
    const res = await analyticsAPI.venueDetail(name);
    setDetail(res.data);
  };

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)' }}>Loading venues...</div>;

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Venue Analysis</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Performance statistics across IPL venues</p>

      <div className="chart-container" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>Matches by Venue</h3>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={venues.slice(0, 12).map(v => ({ name: v.venue.length > 20 ? v.venue.substring(0, 18) + '..' : v.venue, matches: v.matches, fullName: v.venue }))} layout="vertical">
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis type="number" stroke="var(--text-muted)" fontSize={12} />
            <YAxis type="category" dataKey="name" width={160} stroke="var(--text-muted)" fontSize={10} />
            <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }} />
            <Bar dataKey="matches" fill="#10b981" radius={[0, 6, 6, 0]} onClick={(d) => loadVenue(d.fullName)} style={{ cursor: 'pointer' }} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Venue List */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        {venues.map((v, i) => (
          <div key={i} className="stat-card" style={{ cursor: 'pointer' }} onClick={() => loadVenue(v.venue)}>
            <h4 style={{ fontSize: '0.85rem', fontWeight: 600, marginBottom: 4 }}>{v.venue}</h4>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{v.city} - {v.matches} matches</p>
          </div>
        ))}
      </div>

      {detail && (
        <div className="chart-container animate-fade-in">
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>{detail.venue}</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '1rem' }}>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Matches</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>{detail.matches_played}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Avg 1st Inn</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#6366f1' }}>{detail.avg_first_innings_score}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Avg 2nd Inn</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#f59e0b' }}>{detail.avg_second_innings_score}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Highest</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700, color: '#10b981' }}>{detail.highest_score}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Bat 1st Wins</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>{detail.bat_first_wins}</h3></div>
            <div className="stat-card"><p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Field 1st Wins</p><h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>{detail.field_first_wins}</h3></div>
          </div>
        </div>
      )}
    </div>
  );
}
