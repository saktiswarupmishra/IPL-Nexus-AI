import { useState } from 'react';
import { recommendAPI } from '../services/api';
import { Trophy, Star, Users } from 'lucide-react';

const TEAMS = [
  'Chennai Super Kings', 'Mumbai Indians', 'Royal Challengers Bangalore',
  'Kolkata Knight Riders', 'Delhi Capitals', 'Sunrisers Hyderabad',
  'Rajasthan Royals', 'Punjab Kings', 'Gujarat Titans', 'Lucknow Super Giants',
];
const VENUES = [
  'Wankhede Stadium', 'M Chinnaswamy Stadium', 'MA Chidambaram Stadium',
  'Eden Gardens', 'Arun Jaitley Stadium', 'Rajiv Gandhi Intl Stadium',
];

export default function FantasyXIPage() {
  const [form, setForm] = useState({ team1: TEAMS[0], team2: TEAMS[1], venue: VENUES[0] });
  const [result, setResult] = useState(null);
  const [similarSearch, setSimilarSearch] = useState('');
  const [similarResult, setSimilarResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const getFantasy = async () => {
    setLoading(true);
    try {
      const res = await recommendAPI.fantasyXI(form);
      setResult(res.data);
    } catch (e) { console.error(e); }
    setLoading(false);
  };

  const getSimilar = async () => {
    if (!similarSearch.trim()) return;
    try {
      const res = await recommendAPI.similarPlayers(similarSearch.trim(), 5);
      setSimilarResult(res.data);
    } catch (e) { console.error(e); }
  };

  const selectStyle = {
    width: '100%', padding: '10px 12px', borderRadius: 10, fontSize: '0.85rem',
    border: '1px solid var(--border-color)', background: 'var(--bg-card)',
    color: 'var(--text-primary)', outline: 'none',
  };

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Fantasy XI Recommender</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>AI-powered fantasy cricket team selection and player similarity</p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Fantasy XI Form */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Trophy size={20} color="#f59e0b" /> Generate Fantasy XI
          </h3>
          <div style={{ display: 'grid', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>Team 1</label>
              <select style={selectStyle} value={form.team1} onChange={e => setForm({ ...form, team1: e.target.value })}>
                {TEAMS.map(t => <option key={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>Team 2</label>
              <select style={selectStyle} value={form.team2} onChange={e => setForm({ ...form, team2: e.target.value })}>
                {TEAMS.filter(t => t !== form.team1).map(t => <option key={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>Venue</label>
              <select style={selectStyle} value={form.venue} onChange={e => setForm({ ...form, venue: e.target.value })}>
                {VENUES.map(v => <option key={v}>{v}</option>)}
              </select>
            </div>
            <button className="btn-primary" onClick={getFantasy} disabled={loading}>
              {loading ? 'Generating...' : 'Generate Fantasy XI'}
            </button>
          </div>
        </div>

        {/* Player Similarity */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Users size={20} color="#6366f1" /> Player Similarity Engine
          </h3>
          <div style={{ display: 'flex', gap: 8, marginBottom: '1rem' }}>
            <input
              placeholder="Enter player name (e.g. V Kohli)"
              value={similarSearch}
              onChange={e => setSimilarSearch(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && getSimilar()}
              style={{ ...selectStyle, flex: 1 }}
            />
            <button className="btn-primary" onClick={getSimilar}>Find</button>
          </div>

          {similarResult && (
            <div className="animate-fade-in">
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                Players similar to <strong style={{ color: 'var(--ipl-primary)' }}>{similarResult.query_player}</strong>
              </p>
              {similarResult.similar_players?.length > 0 ? (
                <div style={{ display: 'grid', gap: 8 }}>
                  {similarResult.similar_players.map((p, i) => (
                    <div key={i} style={{
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                      padding: '10px 14px', background: 'var(--bg-tertiary)', borderRadius: 10,
                    }}>
                      <div>
                        <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>{p.name}</span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginLeft: 8 }}>
                          {p.runs}r / {p.wickets}w
                        </span>
                      </div>
                      <span style={{
                        fontSize: '0.75rem', fontWeight: 700, padding: '3px 10px', borderRadius: 20,
                        background: p.similarity > 0.8 ? 'rgba(16,185,129,0.15)' : 'rgba(99,102,241,0.15)',
                        color: p.similarity > 0.8 ? '#10b981' : '#6366f1',
                      }}>
                        {(p.similarity * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>No similar players found. Try a different name.</p>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Fantasy XI Results */}
      {result && (
        <div className="chart-container animate-fade-in">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Recommended Fantasy XI</h3>
            <span style={{ fontSize: '0.8rem', color: 'var(--ipl-accent)', fontWeight: 600 }}>
              Total Score: {result.total_points_predicted}
            </span>
          </div>

          {/* Captain & VC */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div style={{ padding: '1rem', background: 'linear-gradient(135deg, rgba(245,158,11,0.1), rgba(245,158,11,0.05))', borderRadius: 12, border: '1px solid rgba(245,158,11,0.2)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
                <Star size={16} color="#f59e0b" fill="#f59e0b" />
                <span style={{ fontSize: '0.7rem', color: '#f59e0b', fontWeight: 600, textTransform: 'uppercase' }}>Captain</span>
              </div>
              <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>{result.captain?.name}</h4>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{result.captain?.team} - Score: {result.captain?.score}</p>
            </div>
            <div style={{ padding: '1rem', background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(99,102,241,0.05))', borderRadius: 12, border: '1px solid rgba(99,102,241,0.2)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
                <Star size={16} color="#6366f1" />
                <span style={{ fontSize: '0.7rem', color: '#6366f1', fontWeight: 600, textTransform: 'uppercase' }}>Vice Captain</span>
              </div>
              <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>{result.vice_captain?.name}</h4>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{result.vice_captain?.team} - Score: {result.vice_captain?.score}</p>
            </div>
          </div>

          {/* XI Table */}
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border-color)' }}>
                <th style={{ textAlign: 'left', padding: '10px', color: 'var(--text-muted)' }}>#</th>
                <th style={{ textAlign: 'left', padding: '10px', color: 'var(--text-muted)' }}>Player</th>
                <th style={{ textAlign: 'center', padding: '10px', color: 'var(--text-muted)' }}>Team</th>
                <th style={{ textAlign: 'center', padding: '10px', color: 'var(--text-muted)' }}>Runs</th>
                <th style={{ textAlign: 'center', padding: '10px', color: 'var(--text-muted)' }}>Wkts</th>
                <th style={{ textAlign: 'center', padding: '10px', color: 'var(--text-muted)' }}>SR</th>
                <th style={{ textAlign: 'center', padding: '10px', color: 'var(--text-muted)' }}>Score</th>
              </tr>
            </thead>
            <tbody>
              {(result.fantasy_xi || []).map((p, i) => (
                <tr key={i} style={{ borderBottom: '1px solid var(--border-color)', background: i < 2 ? 'rgba(99,102,241,0.05)' : undefined }}>
                  <td style={{ padding: '10px', color: 'var(--text-muted)' }}>{i + 1}</td>
                  <td style={{ padding: '10px', fontWeight: 600 }}>{p.name}</td>
                  <td style={{ textAlign: 'center', padding: '10px', fontSize: '0.75rem' }}>{p.team?.split(' ').pop()}</td>
                  <td style={{ textAlign: 'center', padding: '10px' }}>{p.runs}</td>
                  <td style={{ textAlign: 'center', padding: '10px' }}>{p.wickets}</td>
                  <td style={{ textAlign: 'center', padding: '10px' }}>{p.strike_rate}</td>
                  <td style={{ textAlign: 'center', padding: '10px', fontWeight: 700, color: '#6366f1' }}>{p.score}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
