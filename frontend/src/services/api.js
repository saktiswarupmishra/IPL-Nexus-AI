import axios from 'axios';

const API_URL = '/api';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

// Auth
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
};

// Analytics
export const analyticsAPI = {
  dashboard: () => api.get('/analytics/dashboard'),
  teams: () => api.get('/analytics/teams'),
  teamDetail: (name) => api.get(`/analytics/teams/${encodeURIComponent(name)}`),
  players: () => api.get('/analytics/players'),
  playerDetail: (name) => api.get(`/analytics/players/${encodeURIComponent(name)}`),
  venues: () => api.get('/analytics/venues'),
  venueDetail: (name) => api.get(`/analytics/venues/${encodeURIComponent(name)}`),
  tossImpact: () => api.get('/analytics/toss-impact'),
  powerplay: (team) => api.get('/analytics/powerplay', { params: { team } }),
  deathOvers: (team) => api.get('/analytics/death-overs', { params: { team } }),
  headToHead: (t1, t2) => api.get('/analytics/head-to-head', { params: { team1: t1, team2: t2 } }),
};

// Predictions
export const predictionAPI = {
  matchWinner: (data) => api.post('/predict/match-winner', data),
  winProbability: (data) => api.post('/predict/win-probability', data),
  models: () => api.get('/predict/models'),
};

// Recommendations
export const recommendAPI = {
  fantasyXI: (data) => api.post('/recommend/fantasy-xi', data),
  captain: (data) => api.post('/recommend/captain', data),
  viceCaptain: (data) => api.post('/recommend/vice-captain', data),
  similarPlayers: (name, n) => api.get(`/recommend/similar-players/${encodeURIComponent(name)}`, { params: { top_n: n } }),
};

// AI
export const aiAPI = {
  chat: (message, sessionId) => api.post('/ai/chat', { message, session_id: sessionId }),
  nlq: (query) => api.post('/ai/nlq', { query }),
  commentary: (matchId, over) => api.post('/ai/commentary', { match_id: matchId, over }),
  insights: () => api.get('/ai/insights'),
  report: (data) => api.post('/ai/report', data),
};

export default api;
