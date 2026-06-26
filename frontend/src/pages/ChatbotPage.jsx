import { useState, useRef, useEffect } from 'react';
import { aiAPI } from '../services/api';
import { Send, Bot, User, Sparkles, Lightbulb } from 'lucide-react';

export default function ChatbotPage() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I\'m your IPL Cricket AI Assistant. Ask me anything about IPL history, team records, player stats, or match analysis!' }
  ]);
  const [input, setInput] = useState('');
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    aiAPI.insights().then(r => setInsights(r.data)).catch(() => {});
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setLoading(true);
    try {
      const res = await aiAPI.chat(userMsg);
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' }]);
    }
    setLoading(false);
  };

  const quickQuestions = [
    'Who has the most runs in IPL history?',
    'Which team has won the most IPL titles?',
    'Best powerplay batsmen in IPL?',
    'Impact of toss on IPL matches?',
  ];

  return (
    <div>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 4 }}>AI Cricket Chatbot</h1>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '1.5rem' }}>Ask questions about IPL stats, records, and analysis</p>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', gap: '1.5rem' }}>
        {/* Chat Window */}
        <div className="chart-container" style={{ display: 'flex', flexDirection: 'column', height: '70vh', padding: 0, overflow: 'hidden' }}>
          {/* Messages */}
          <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem' }}>
            {messages.map((msg, i) => (
              <div key={i} style={{
                display: 'flex', gap: 10, marginBottom: '1rem',
                flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
                animation: `fadeInUp 0.3s ease-out ${i * 50}ms both`,
              }}>
                <div style={{
                  width: 32, height: 32, borderRadius: '50%', flexShrink: 0,
                  background: msg.role === 'user' ? 'linear-gradient(135deg, #6366f1, #4f46e5)' : 'linear-gradient(135deg, #f59e0b, #d97706)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                }}>
                  {msg.role === 'user' ? <User size={16} color="white" /> : <Bot size={16} color="white" />}
                </div>
                <div style={{
                  maxWidth: '70%', padding: '10px 14px', borderRadius: 12, fontSize: '0.85rem', lineHeight: 1.5,
                  background: msg.role === 'user' ? 'var(--ipl-primary)' : 'var(--bg-tertiary)',
                  color: msg.role === 'user' ? 'white' : 'var(--text-primary)',
                  borderBottomRightRadius: msg.role === 'user' ? 2 : 12,
                  borderBottomLeftRadius: msg.role === 'user' ? 12 : 2,
                }}>
                  {msg.content}
                </div>
              </div>
            ))}
            {loading && (
              <div style={{ display: 'flex', gap: 10, marginBottom: '1rem' }}>
                <div style={{ width: 32, height: 32, borderRadius: '50%', background: 'linear-gradient(135deg, #f59e0b, #d97706)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Bot size={16} color="white" />
                </div>
                <div style={{ padding: '10px 14px', background: 'var(--bg-tertiary)', borderRadius: 12, fontSize: '0.85rem' }}>
                  <span style={{ animation: 'pulse 1.5s infinite' }}>Thinking...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Questions */}
          <div style={{ padding: '0 1.5rem 0.75rem', display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {quickQuestions.map((q, i) => (
              <button key={i} onClick={() => { setInput(q); }}
                style={{
                  padding: '5px 10px', borderRadius: 16, fontSize: '0.7rem',
                  border: '1px solid var(--border-color)', background: 'var(--bg-tertiary)',
                  color: 'var(--text-secondary)', cursor: 'pointer', transition: 'all 150ms',
                }}>
                {q}
              </button>
            ))}
          </div>

          {/* Input */}
          <div style={{ padding: '1rem 1.5rem', borderTop: '1px solid var(--border-color)', display: 'flex', gap: 8 }}>
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && sendMessage()}
              placeholder="Ask about IPL stats, records, predictions..."
              style={{
                flex: 1, padding: '10px 14px', borderRadius: 10,
                border: '1px solid var(--border-color)', background: 'var(--bg-tertiary)',
                color: 'var(--text-primary)', fontSize: '0.85rem', outline: 'none',
              }}
            />
            <button className="btn-primary" onClick={sendMessage} disabled={loading}
              style={{ padding: '10px 16px', display: 'flex', alignItems: 'center', gap: 6 }}>
              <Send size={16} />
            </button>
          </div>
        </div>

        {/* Insights Sidebar */}
        <div className="chart-container" style={{ height: '70vh', overflowY: 'auto' }}>
          <h3 style={{ fontSize: '0.9rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: 6 }}>
            <Sparkles size={16} color="#f59e0b" /> AI Insights
          </h3>
          {insights?.insights?.length > 0 ? (
            <div style={{ display: 'grid', gap: 10 }}>
              {insights.insights.map((ins, i) => (
                <div key={i} style={{
                  padding: '12px', background: 'var(--bg-tertiary)', borderRadius: 10,
                  borderLeft: '3px solid var(--ipl-primary)',
                  animation: `fadeInUp 0.4s ease-out ${i * 100}ms both`,
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
                    <Lightbulb size={14} color="#f59e0b" />
                    <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-primary)' }}>{ins.title}</span>
                  </div>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{ins.insight}</p>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Loading insights...</p>
          )}
        </div>
      </div>
    </div>
  );
}
