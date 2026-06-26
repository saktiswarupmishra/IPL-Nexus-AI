import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider, useAuth } from './context/AuthContext';
import AppShell from './components/layout/AppShell';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import TeamAnalysisPage from './pages/TeamAnalysisPage';
import PlayerAnalysisPage from './pages/PlayerAnalysisPage';
import VenueAnalysisPage from './pages/VenueAnalysisPage';
import TossImpactPage from './pages/TossImpactPage';
import PowerplayPage from './pages/PowerplayPage';
import DeathOversPage from './pages/DeathOversPage';
import PredictionsPage from './pages/PredictionsPage';
import FantasyXIPage from './pages/FantasyXIPage';
import ChatbotPage from './pages/ChatbotPage';
import ReportsPage from './pages/ReportsPage';

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" replace />;
}

function AppRoutes() {
  const { isAuthenticated } = useAuth();

  return (
    <Routes>
      <Route path="/login" element={isAuthenticated ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route element={<ProtectedRoute><AppShell /></ProtectedRoute>}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/teams" element={<TeamAnalysisPage />} />
        <Route path="/players" element={<PlayerAnalysisPage />} />
        <Route path="/venues" element={<VenueAnalysisPage />} />
        <Route path="/toss" element={<TossImpactPage />} />
        <Route path="/powerplay" element={<PowerplayPage />} />
        <Route path="/death-overs" element={<DeathOversPage />} />
        <Route path="/predictions" element={<PredictionsPage />} />
        <Route path="/fantasy" element={<FantasyXIPage />} />
        <Route path="/chatbot" element={<ChatbotPage />} />
        <Route path="/reports" element={<ReportsPage />} />
      </Route>
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <ThemeProvider>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </ThemeProvider>
    </BrowserRouter>
  );
}
