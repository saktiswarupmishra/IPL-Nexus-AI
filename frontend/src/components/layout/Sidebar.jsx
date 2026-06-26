import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, User, MapPin, Coins, Zap, Skull,
  Brain, Trophy, MessageCircle, FileText, BarChart3
} from 'lucide-react';

const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/teams', label: 'Team Analysis', icon: Users },
  { path: '/players', label: 'Player Analysis', icon: User },
  { path: '/venues', label: 'Venue Analysis', icon: MapPin },
  { path: '/toss', label: 'Toss Impact', icon: Coins },
  { path: '/powerplay', label: 'Powerplay', icon: Zap },
  { path: '/death-overs', label: 'Death Overs', icon: Skull },
  { path: '/predictions', label: 'Predictions', icon: Brain },
  { path: '/fantasy', label: 'Fantasy XI', icon: Trophy },
  { path: '/chatbot', label: 'AI Chatbot', icon: MessageCircle },
  { path: '/reports', label: 'Reports', icon: FileText },
];

export default function Sidebar({ isOpen, onClose }) {
  return (
    <>
      {isOpen && (
        <div className="fixed inset-0 bg-black/50 z-30 md:hidden" onClick={onClose} />
      )}
      <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
        {/* Logo */}
        <div style={{ padding: '1.25rem 1.5rem', borderBottom: '1px solid var(--border-color)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              width: 36, height: 36, borderRadius: 10,
              background: 'linear-gradient(135deg, var(--ipl-primary), var(--ipl-accent))',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '1.1rem', fontWeight: 800, color: 'white'
            }}>
              <BarChart3 size={20} />
            </div>
            <div>
              <h1 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-primary)', lineHeight: 1.2 }}>
                IPL Nexus
              </h1>
              <span style={{ fontSize: '0.65rem', color: 'var(--ipl-primary)', fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase' }}>
                Intelligence Hub
              </span>
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav style={{ flex: 1, padding: '0.75rem', overflowY: 'auto' }}>
          <div style={{ fontSize: '0.65rem', textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--text-muted)', padding: '8px 16px', fontWeight: 600 }}>
            Analytics
          </div>
          {navItems.slice(0, 7).map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
              onClick={onClose}
            >
              <item.icon size={18} />
              {item.label}
            </NavLink>
          ))}

          <div style={{ fontSize: '0.65rem', textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--text-muted)', padding: '16px 16px 8px', fontWeight: 600 }}>
            Intelligence
          </div>
          {navItems.slice(7).map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
              onClick={onClose}
            >
              <item.icon size={18} />
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div style={{
          padding: '1rem 1.5rem',
          borderTop: '1px solid var(--border-color)',
          fontSize: '0.7rem',
          color: 'var(--text-muted)'
        }}>
          IPL Data: 2008-2025
        </div>
      </aside>
    </>
  );
}
