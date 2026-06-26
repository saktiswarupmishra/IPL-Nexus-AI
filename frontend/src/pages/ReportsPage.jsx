import { useState } from 'react';
import { aiAPI } from '../services/api';
import { FileText, Download, Search } from 'lucide-react';

export default function ReportsPage() {
  const [reportType, setReportType] = useState('team');
  const [entityName, setEntityName] = useState('Chennai Super Kings');
  const [reportData, setReportData] = useState(null);
  const [nlqQuery, setNlqQuery] = useState('');
  const [nlqResult, setNlqResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const generateReport = async () => {
    setLoading(true);
    try {
      const res = await aiAPI.report({ report_type: reportType, entity_name: entityName });
      setReportData(res.data);
    } catch (e) { console.error(e); }
    setLoading(false);
  };

  const runNLQ = async () => {
    if (!nlqQuery.trim()) return;
    try {
      const res = await aiAPI.nlq(nlqQuery);
      setNlqResult(res.data);
    } catch (e) { console.error(e); }
  };

  const selectStyle = {
    width: '100%', padding: '10px 12px', borderRadius: 10, fontSize: '0.85rem',
    border: '1px solid var(--border-color)', background: 'var(--bg-card)',
    color: 'var(--text-primary)', outline: 'none',
  };

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>Reports & Intelligence</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Generate reports and query data with natural language</p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Report Generator */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <FileText size={20} color="#6366f1" /> Report Generator
          </h3>
          <div style={{ display: 'grid', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>Report Type</label>
              <select style={selectStyle} value={reportType} onChange={e => setReportType(e.target.value)}>
                <option value="team">Team Report</option>
                <option value="player">Player Report</option>
                <option value="season">Season Report</option>
              </select>
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 6 }}>Entity Name</label>
              <input style={selectStyle} value={entityName} onChange={e => setEntityName(e.target.value)} placeholder="e.g. Chennai Super Kings or V Kohli" />
            </div>
            <button className="btn-primary" onClick={generateReport} disabled={loading}>
              {loading ? 'Generating...' : 'Generate Report'}
            </button>
          </div>
        </div>

        {/* NLQ */}
        <div className="chart-container">
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Search size={20} color="#f59e0b" /> Natural Language Query
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>Ask questions in plain English</p>
          <div style={{ display: 'flex', gap: 8, marginBottom: '1rem' }}>
            <input
              value={nlqQuery}
              onChange={e => setNlqQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && runNLQ()}
              placeholder="How many matches has CSK won?"
              style={{ ...selectStyle, flex: 1 }}
            />
            <button className="btn-primary" onClick={runNLQ}>Query</button>
          </div>
          {nlqResult && (
            <div className="animate-fade-in" style={{ padding: '1rem', background: 'var(--bg-tertiary)', borderRadius: 10, fontSize: '0.85rem', lineHeight: 1.6 }}>
              <p style={{ fontWeight: 600, marginBottom: 6, color: 'var(--ipl-primary)' }}>Result:</p>
              <pre style={{ whiteSpace: 'pre-wrap', color: 'var(--text-primary)', fontFamily: 'inherit' }}>{nlqResult.result}</pre>
            </div>
          )}
        </div>
      </div>

      {/* Report Output */}
      {reportData && (
        <div className="chart-container animate-fade-in">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>{reportData.entity} - {reportData.report_type} Report</h3>
            <button className="btn-secondary" style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem' }}>
              <Download size={14} /> Export
            </button>
          </div>
          <pre style={{
            background: 'var(--bg-tertiary)', padding: '1rem', borderRadius: 10,
            fontSize: '0.8rem', overflowX: 'auto', maxHeight: 400, lineHeight: 1.5,
            color: 'var(--text-primary)', fontFamily: 'monospace',
          }}>
            {JSON.stringify(reportData.data, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
