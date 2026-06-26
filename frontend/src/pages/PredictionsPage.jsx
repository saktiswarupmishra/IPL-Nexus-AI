import { useState } from 'react';
import { predictionAPI } from '../services/api';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { Brain, TrendingUp, Activity, Timer } from 'lucide-react';

const TEAMS = [
  'Chennai Super Kings', 'Mumbai Indians', 'Royal Challengers Bangalore',
  'Kolkata Knight Riders', 'Delhi Capitals', 'Sunrisers Hyderabad',
  'Rajasthan Royals', 'Punjab Kings', 'Gujarat Titans', 'Lucknow Super Giants',
];

const VENUES = [
  'Wankhede Stadium', 'M Chinnaswamy Stadium', 'MA Chidambaram Stadium',
  'Eden Gardens', 'Arun Jaitley Stadium', 'Rajiv Gandhi Intl Stadium',
  'Sawai Mansingh Stadium', 'IS Bindra Stadium', 'Narendra Modi Stadium',
];

export default function PredictionsPage() {
  const [activeTab, setActiveTab] = useState('preMatch');
  
  // Pre-Match State
  const [form, setForm] = useState({ 
    team1: TEAMS[0], 
    team2: TEAMS[1], 
    venue: VENUES[0], 
    toss_winner: TEAMS[0], 
    toss_decision: 'bat' 
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  // Live Probability State
  const [liveForm, setLiveForm] = useState({
    team1: TEAMS[0],
    team2: TEAMS[1],
    venue: VENUES[0],
    innings: 1,
    current_score: 50,
    current_wickets: 2,
    current_over: 6.0,
    target: 180
  });
  const [liveResult, setLiveResult] = useState(null);
  const [liveLoading, setLiveLoading] = useState(false);

  const handlePredict = async () => {
    setLoading(true);
    try {
      const res = await predictionAPI.matchWinner(form);
      setResult(res.data);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const handleLivePredict = async () => {
    setLiveLoading(true);
    try {
      const res = await predictionAPI.winProbability({
        ...liveForm,
        innings: Number(liveForm.innings),
        current_score: Number(liveForm.current_score),
        current_wickets: Number(liveForm.current_wickets),
        current_over: Number(liveForm.current_over),
        target: liveForm.innings === 2 ? Number(liveForm.target) : undefined
      });
      setLiveResult(res.data);
    } catch (e) {
      console.error(e);
    }
    setLiveLoading(false);
  };

  const selectStyle = {
    width: '100%', padding: '10px 12px', borderRadius: 10, fontSize: '0.85rem',
    border: '1px solid var(--border-color)', background: 'var(--bg-card)',
    color: 'var(--text-primary)', outline: 'none', cursor: 'pointer',
  };
  const inputStyle = {
    width: '100%', padding: '10px 12px', borderRadius: 10, fontSize: '0.85rem',
    border: '1px solid var(--border-color)', background: 'var(--bg-card)',
    color: 'var(--text-primary)', outline: 'none',
  };
  const labelStyle = { display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6, fontWeight: 500 };

  const probData = result ? [
    { name: form.team1, value: Math.round((result.win_probability[form.team1] || 0.5) * 100) },
    { name: form.team2, value: Math.round((result.win_probability[form.team2] || 0.5) * 100) },
  ] : [];

  const liveProbData = liveResult ? [
    { name: liveForm.team1, value: Math.round((liveResult.team1_probability || 0.5) * 100) },
    { name: liveForm.team2, value: Math.round((liveResult.team2_probability || 0.5) * 100) },
  ] : [];

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Match Predictions</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>
        ML-powered match winner and win probability predictions
      </p>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
        <button 
          onClick={() => setActiveTab('preMatch')}
          className={`tab-btn ${activeTab === 'preMatch' ? 'active' : ''}`}
          style={{
            padding: '0.6rem 1.2rem', borderRadius: 8, border: 'none', fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer',
            background: activeTab === 'preMatch' ? 'var(--ipl-primary)' : 'transparent',
            color: activeTab === 'preMatch' ? 'white' : 'var(--text-muted)',
            transition: 'all 0.2s ease',
          }}
        >
          Pre-Match Predictor
        </button>
        <button 
          onClick={() => setActiveTab('liveProb')}
          className={`tab-btn ${activeTab === 'liveProb' ? 'active' : ''}`}
          style={{
            padding: '0.6rem 1.2rem', borderRadius: 8, border: 'none', fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer',
            background: activeTab === 'liveProb' ? 'var(--ipl-primary)' : 'transparent',
            color: activeTab === 'liveProb' ? 'white' : 'var(--text-muted)',
            transition: 'all 0.2s ease',
          }}
        >
          Live Win Probability
        </button>
      </div>

      {activeTab === 'preMatch' ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
          {/* Form */}
          <div className="chart-container animate-fade-in">
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Brain size={20} color="var(--ipl-primary)" /> Predict Match Winner
            </h3>
            <div style={{ display: 'grid', gap: '1rem' }}>
              <div>
                <label style={labelStyle}>Team 1</label>
                <select style={selectStyle} value={form.team1} onChange={e => setForm({ ...form, team1: e.target.value })}>
                  {TEAMS.map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>
              <div>
                <label style={labelStyle}>Team 2</label>
                <select style={selectStyle} value={form.team2} onChange={e => setForm({ ...form, team2: e.target.value })}>
                  {TEAMS.filter(t => t !== form.team1).map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>
              <div>
                <label style={labelStyle}>Venue</label>
                <select style={selectStyle} value={form.venue} onChange={e => setForm({ ...form, venue: e.target.value })}>
                  {VENUES.map(v => <option key={v} value={v}>{v}</option>)}
                </select>
              </div>
              <div>
                <label style={labelStyle}>Toss Winner</label>
                <select style={selectStyle} value={form.toss_winner} onChange={e => setForm({ ...form, toss_winner: e.target.value })}>
                  <option value={form.team1}>{form.team1}</option>
                  <option value={form.team2}>{form.team2}</option>
                </select>
              </div>
              <div>
                <label style={labelStyle}>Toss Decision</label>
                <select style={selectStyle} value={form.toss_decision} onChange={e => setForm({ ...form, toss_decision: e.target.value })}>
                  <option value="bat">Bat First</option>
                  <option value="field">Field First</option>
                </select>
              </div>
              <button className="btn-primary" onClick={handlePredict} disabled={loading} style={{ marginTop: 8 }}>
                {loading ? 'Predicting...' : 'Predict Winner'}
              </button>
            </div>
          </div>

          {/* Results */}
          <div className="chart-container animate-fade-in">
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
              <TrendingUp size={20} color="#10b981" /> Prediction Result
            </h3>
            {result ? (
              <div className="animate-fade-in">
                <div style={{
                  textAlign: 'center', padding: '1.5rem', marginBottom: '1rem',
                  background: 'linear-gradient(135deg, rgba(99,102,241,0.1), rgba(245,158,11,0.1))',
                  borderRadius: 16, border: '1px solid var(--border-color)',
                }}>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 8 }}>Predicted Winner</p>
                  <h2 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#10b981' }}>{result.predicted_winner}</h2>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
                    Confidence: <strong style={{ color: 'var(--ipl-primary)' }}>{(result.confidence * 100).toFixed(1)}%</strong>
                  </p>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: 4 }}>Model: {result.model_used}</p>
                </div>

                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie data={probData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={50} outerRadius={90}
                      label={({ name, value }) => `${name.split(' ').pop()} ${value}%`} fontSize={11}>
                      <Cell fill="#6366f1" /><Cell fill="#f59e0b" />
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>

                {result.features_importance && (
                  <div style={{ marginTop: '1rem' }}>
                    <h4 style={{ fontSize: '0.85rem', fontWeight: 600, marginBottom: 8 }}>Feature Importance</h4>
                    {Object.entries(result.features_importance).map(([k, v]) => (
                      <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', width: 120 }}>{k.replace(/_/g, ' ')}</span>
                        <div style={{ flex: 1, height: 8, background: 'var(--bg-tertiary)', borderRadius: 4, overflow: 'hidden' }}>
                          <div style={{ width: `${v * 100}%`, height: '100%', background: 'var(--ipl-primary)', borderRadius: 4, transition: 'width 0.5s ease' }} />
                        </div>
                        <span style={{ fontSize: '0.75rem', fontWeight: 600, width: 40 }}>{(v * 100).toFixed(0)}%</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                <Brain size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                <p>Select teams and venue, then click Predict</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem' }}>
          {/* Live Form */}
          <div className="chart-container animate-fade-in">
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Timer size={20} color="var(--ipl-primary)" /> Live Match Details
            </h3>
            <div style={{ display: 'grid', gap: '1rem' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={labelStyle}>Batting Team (Team 1)</label>
                  <select style={selectStyle} value={liveForm.team1} onChange={e => setLiveForm({ ...liveForm, team1: e.target.value })}>
                    {TEAMS.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Bowling Team (Team 2)</label>
                  <select style={selectStyle} value={liveForm.team2} onChange={e => setLiveForm({ ...liveForm, team2: e.target.value })}>
                    {TEAMS.filter(t => t !== liveForm.team1).map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
              </div>
              <div>
                <label style={labelStyle}>Venue</label>
                <select style={selectStyle} value={liveForm.venue} onChange={e => setLiveForm({ ...liveForm, venue: e.target.value })}>
                  {VENUES.map(v => <option key={v} value={v}>{v}</option>)}
                </select>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={labelStyle}>Innings</label>
                  <select style={selectStyle} value={liveForm.innings} onChange={e => setLiveForm({ ...liveForm, innings: Number(e.target.value) })}>
                    <option value={1}>1st Innings</option>
                    <option value={2}>2nd Innings</option>
                  </select>
                </div>
                <div>
                  <label style={labelStyle}>Current Score</label>
                  <input style={inputStyle} type="number" min={0} value={liveForm.current_score} onChange={e => setLiveForm({ ...liveForm, current_score: Number(e.target.value) })} />
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label style={labelStyle}>Wickets Lost</label>
                  <input style={inputStyle} type="number" min={0} max={10} value={liveForm.current_wickets} onChange={e => setLiveForm({ ...liveForm, current_wickets: Number(e.target.value) })} />
                </div>
                <div>
                  <label style={labelStyle}>Overs Completed</label>
                  <input style={inputStyle} type="number" min={0} max={20} step={0.1} value={liveForm.current_over} onChange={e => setLiveForm({ ...liveForm, current_over: Number(e.target.value) })} />
                </div>
              </div>
              {liveForm.innings === 2 && (
                <div>
                  <label style={labelStyle}>Target Score</label>
                  <input style={inputStyle} type="number" min={1} value={liveForm.target} onChange={e => setLiveForm({ ...liveForm, target: Number(e.target.value) })} />
                </div>
              )}
              <button className="btn-primary" onClick={handleLivePredict} disabled={liveLoading} style={{ marginTop: 8 }}>
                {liveLoading ? 'Calculating...' : 'Calculate Win Probability'}
              </button>
            </div>
          </div>

          {/* Live Results */}
          <div className="chart-container animate-fade-in">
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
              <Activity size={20} color="#10b981" /> Live Probability & Momentum
            </h3>
            {liveResult ? (
              <div className="animate-fade-in">
                <div style={{
                  textAlign: 'center', padding: '1.5rem', marginBottom: '1rem',
                  background: 'linear-gradient(135deg, rgba(16,185,129,0.1), rgba(99,102,241,0.1))',
                  borderRadius: 16, border: '1px solid var(--border-color)',
                }}>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 8 }}>Predicted Winner</p>
                  <h2 style={{ fontSize: '1.5rem', fontWeight: 700, color: '#10b981' }}>{liveResult.predicted_winner}</h2>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: 4 }}>
                    Momentum Advantage: <strong style={{ color: 'var(--ipl-primary)', textTransform: 'capitalize' }}>{liveResult.momentum}</strong>
                  </p>
                </div>

                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie data={liveProbData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={50} outerRadius={90}
                      label={({ name, value }) => `${name.split(' ').pop()} ${value}%`} fontSize={11}>
                      <Cell fill="#6366f1" /><Cell fill="#f59e0b" />
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem', textAlign: 'center' }}>
                  <div style={{ padding: '0.75rem', background: 'var(--bg-tertiary)', borderRadius: 10 }}>
                    <span style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: 4 }}>{liveForm.team1}</span>
                    <strong style={{ fontSize: '1.2rem', color: '#6366f1' }}>{(liveResult.team1_probability * 100).toFixed(0)}%</strong>
                  </div>
                  <div style={{ padding: '0.75rem', background: 'var(--bg-tertiary)', borderRadius: 10 }}>
                    <span style={{ display: 'block', fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: 4 }}>{liveForm.team2}</span>
                    <strong style={{ fontSize: '1.2rem', color: '#f59e0b' }}>{(liveResult.team2_probability * 100).toFixed(0)}%</strong>
                  </div>
                </div>
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                <Activity size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                <p>Fill in current match state and calculate probability</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
