<![CDATA[<div align="center">

# 🏏 IPL Nexus — Intelligence Hub

### Production-Grade Cricket Analytics & AI Platform

<br/>

[![CI/CD Pipeline](https://github.com/saktiswarupmishra/IPL-Nexus-AI/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/saktiswarupmishra/IPL-Nexus-AI/actions/workflows/ci-cd.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Node 20+](https://img.shields.io/badge/node-20+-339933.svg?style=flat-square&logo=nodedotjs&logoColor=white)](https://nodejs.org/)

<br/>

<p align="center">
  <strong>A comprehensive, multi-service IPL analytics platform with ML predictions, AI chatbot, fantasy recommendations, and real-time dashboards — built with the FARM stack.</strong>
</p>

<br/>

### 🛠️ Built With

[![Languages Used](https://skillicons.dev/icons?i=python,react,typescript,javascript,html,css,tailwind,vite,mongodb,redis,docker,kubernetes,githubactions,nginx&perline=7)](https://skillicons.dev)

<br/>

<table>
  <tr>
    <td align="center"><strong>Backend</strong></td>
    <td>
      <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/></a>
      <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python_3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/></a>
      <a href="https://motor-odm.dev/"><img src="https://img.shields.io/badge/Motor_(Async)-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="Motor"/></a>
      <a href="https://pydantic-docs.helpmanual.io/"><img src="https://img.shields.io/badge/Pydantic_v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic"/></a>
    </td>
  </tr>
  <tr>
    <td align="center"><strong>Frontend</strong></td>
    <td>
      <a href="https://react.dev/"><img src="https://img.shields.io/badge/React_19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React"/></a>
      <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"/></a>
      <a href="https://tailwindcss.com/"><img src="https://img.shields.io/badge/Tailwind_CSS_v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="TailwindCSS"/></a>
      <a href="https://vitejs.dev/"><img src="https://img.shields.io/badge/Vite_8-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"/></a>
      <a href="https://recharts.org/"><img src="https://img.shields.io/badge/Recharts-FF6384?style=for-the-badge&logo=chart.js&logoColor=white" alt="Recharts"/></a>
    </td>
  </tr>
  <tr>
    <td align="center"><strong>ML & AI</strong></td>
    <td>
      <a href="https://scikit-learn.org/"><img src="https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" alt="scikit-learn"/></a>
      <a href="https://xgboost.readthedocs.io/"><img src="https://img.shields.io/badge/XGBoost-FF6600?style=for-the-badge&logo=xgboost&logoColor=white" alt="XGBoost"/></a>
      <a href="https://mlflow.org/"><img src="https://img.shields.io/badge/MLflow-0194E2?style=for-the-badge&logo=mlflow&logoColor=white" alt="MLflow"/></a>
      <a href="https://ai.google.dev/"><img src="https://img.shields.io/badge/Gemini_AI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini"/></a>
      <a href="https://www.langchain.com/"><img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" alt="LangChain"/></a>
    </td>
  </tr>
  <tr>
    <td align="center"><strong>Database</strong></td>
    <td>
      <a href="https://www.mongodb.com/"><img src="https://img.shields.io/badge/MongoDB_7-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"/></a>
      <a href="https://redis.io/"><img src="https://img.shields.io/badge/Redis_7-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis"/></a>
    </td>
  </tr>
  <tr>
    <td align="center"><strong>DevOps</strong></td>
    <td>
      <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/></a>
      <a href="https://kubernetes.io/"><img src="https://img.shields.io/badge/Kubernetes-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white" alt="Kubernetes"/></a>
      <a href="https://github.com/features/actions"><img src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions"/></a>
      <a href="https://nginx.org/"><img src="https://img.shields.io/badge/Nginx-009639?style=for-the-badge&logo=nginx&logoColor=white" alt="Nginx"/></a>
    </td>
  </tr>
</table>

<br/>

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Project Structure](#-project-structure) · [API Docs](#-api-documentation) · [Contributing](#-contributing)

</div>

---

## 🎯 Features

### 📊 Analytics Dashboard
| Module | Description |
|--------|-------------|
| **Dashboard Overview** | Total matches, seasons, venues, players, top run scorers, top wicket takers |
| **Team Analysis** | Win/loss records, win percentages, season-by-season performance, head-to-head |
| **Player Analysis** | Batting & bowling stats, radar charts, top performers, player search |
| **Venue Analysis** | Average scores, bat/field first advantage, highest scores by ground |
| **Toss Impact** | Toss win vs match win correlation, season trends, venue-specific toss impact |
| **Powerplay Analysis** | Overs 1-6 performance by team, top PP batsmen & bowlers, run rates |
| **Death Overs** | Overs 17-20 destroyers, death bowling specialists, team scoring patterns |

### 🧠 Machine Learning & Predictions
| Feature | Description |
|---------|-------------|
| **Match Winner Prediction** | XGBoost + RandomForest ensemble with 70%+ accuracy |
| **Live Win Probability** | Real-time win probability calculation based on match state (runs, overs, wickets, target) |
| **Feature Importance** | Explainable AI with feature contribution breakdown |
| **Model Comparison** | Compare multiple ML models side-by-side |
| **Hyperparameter Tuning** | Automated GridSearch for optimal model parameters |

### 🏆 Recommendation Engine
| Feature | Description |
|---------|-------------|
| **Fantasy XI** | AI-recommended playing 11 based on venue, opposition, and form |
| **Captain Pick** | Best captain selection with scoring predictions |
| **Vice-Captain** | Optimal vice-captain recommendation |
| **Player Similarity** | Find similar players based on statistical profiles (cosine similarity) |

### 🤖 AI Features
| Feature | Description |
|---------|-------------|
| **AI Cricket Chatbot** | Natural language Q&A about IPL stats and history |
| **Natural Language Query** | Ask questions in plain English, get data answers |
| **AI Commentary** | Auto-generated ball-by-ball commentary |
| **Automated Insights** | AI-discovered patterns and trends |
| **Report Generator** | Generate team/player/season reports |

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    IPL Nexus Architecture                     │
├─────────────┬──────────────┬───────────────┬────────────────┤
│   Frontend  │   Backend    │  ML Service   │  AI Service    │
│  React.js   │   FastAPI    │  scikit-learn  │  Gemini API   │
│  Tailwind   │   Motor      │  XGBoost      │  LangChain    │
│  Recharts   │   JWT Auth   │  MLflow       │  RAG Engine   │
│  Vite       │   WebSocket  │  SHAP         │  NLQ Engine   │
├─────────────┴──────────────┴───────────────┴────────────────┤
│                        MongoDB                               │
│           (matches, deliveries, players, predictions)        │
├─────────────────────────────────────────────────────────────┤
│                    Infrastructure                            │
│         Docker · Kubernetes · GitHub Actions · MLflow        │
└─────────────────────────────────────────────────────────────┘
```

### Service Communication
```mermaid
graph LR
    A[React Frontend :3000] --> B[FastAPI Backend :8000]
    B --> C[MongoDB :27017]
    B --> D[Redis :6379]
    B --> E[ML Service :8001]
    B --> F[AI Service :8002]
    E --> C
    F --> C
    E --> G[MLflow :5000]
```

---

## 📂 Project Structure

```
IPL-Nexus-AI/
│
├── 🎨 frontend/                 # React + TypeScript + Tailwind CSS
│   ├── src/
│   │   ├── components/          # Reusable UI components (AppShell, Sidebar, etc.)
│   │   ├── pages/               # Route pages (12 pages)
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── TeamAnalysisPage.jsx
│   │   │   ├── PlayerAnalysisPage.jsx
│   │   │   ├── VenueAnalysisPage.jsx
│   │   │   ├── TossImpactPage.jsx
│   │   │   ├── PowerplayPage.jsx
│   │   │   ├── DeathOversPage.jsx
│   │   │   ├── PredictionsPage.jsx
│   │   │   ├── FantasyXIPage.jsx
│   │   │   ├── ChatbotPage.jsx
│   │   │   ├── ReportsPage.jsx
│   │   │   └── LoginPage.jsx
│   │   ├── context/             # React Context (Auth, Theme)
│   │   ├── services/            # API service layer (Axios)
│   │   ├── App.jsx              # Root component with routing
│   │   └── main.jsx             # Entry point
│   ├── vite.config.js           # Vite config with proxy
│   ├── Dockerfile               # Multi-stage build with Nginx
│   └── package.json
│
├── ⚡ backend/                   # FastAPI + Motor (Async MongoDB)
│   ├── app/
│   │   ├── main.py              # FastAPI application entry
│   │   ├── config.py            # Pydantic Settings configuration
│   │   ├── database.py          # MongoDB connection & indexes
│   │   ├── models/              # Pydantic data models
│   │   │   ├── user.py          # User, Auth, Token models
│   │   │   ├── match.py         # Match, Delivery, Team/Player/Venue stats
│   │   │   └── prediction.py    # Prediction request/response models
│   │   ├── routes/              # API route handlers
│   │   │   ├── auth.py          # Registration, Login, JWT refresh
│   │   │   ├── analytics.py     # Dashboard, Teams, Players, Venues
│   │   │   ├── predictions.py   # ML prediction endpoints
│   │   │   ├── recommendations.py # Fantasy XI, Captain picks
│   │   │   └── ai.py            # Chatbot, NLQ, Commentary, Reports
│   │   ├── services/            # Business logic layer
│   │   │   ├── auth_service.py
│   │   │   ├── analytics_service.py
│   │   │   ├── prediction_service.py
│   │   │   ├── recommendation_service.py
│   │   │   └── ai_service.py
│   │   ├── middleware/          # Auth middleware (JWT validation)
│   │   └── utils/               # Security (JWT, hashing) & helpers
│   ├── tests/                   # Pytest test suite
│   │   ├── conftest.py          # Shared fixtures
│   │   └── test_api.py          # API endpoint tests
│   ├── requirements.txt
│   ├── pytest.ini
│   └── Dockerfile
│
├── 🧠 ml_service/               # ML Prediction Service
│   ├── app/
│   │   ├── main.py              # FastAPI ML endpoints
│   │   ├── config.py            # ML service configuration
│   │   ├── train.py             # Model training pipeline
│   │   ├── feature_engineering.py # Feature extraction & transformation
│   │   └── models/              # Model definitions
│   ├── saved_models/            # Persisted trained models (.pkl/.joblib)
│   ├── requirements.txt
│   └── Dockerfile
│
├── 🤖 ai_service/               # AI / Gemini Service
│   ├── app/
│   │   ├── main.py              # FastAPI AI endpoints
│   │   ├── config.py            # AI service configuration
│   │   ├── chatbot.py           # AI Chatbot (Gemini + LangChain)
│   │   ├── nlq_engine.py        # Natural Language Query engine
│   │   ├── commentary.py        # Auto-generated commentary
│   │   └── insights.py          # Automated insight generation
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📊 data_pipeline/            # Data Ingestion
│   └── seed_data.py             # Synthetic IPL data generator (2008-2025)
│
├── ☸️  infrastructure/           # Deployment Configs
│   └── k8s/
│       ├── deployments.yaml     # Kubernetes deployments
│       ├── namespace.yaml       # Namespace definition
│       └── secrets.yaml         # K8s secrets
│
├── 🔄 .github/workflows/       # CI/CD
│   └── ci-cd.yml                # GitHub Actions pipeline
│
├── docker-compose.yml           # Full stack orchestration
├── .env                         # Environment variables (gitignored)
└── .gitignore
```

---

## 🚀 Quick Start

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) | `3.11+` | Backend, ML & AI services |
| ![Node.js](https://img.shields.io/badge/Node.js-339933?style=flat-square&logo=nodedotjs&logoColor=white) | `20+` | Frontend build & dev server |
| ![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white) | `7+` | Primary database |
| ![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white) | `7+` | Caching layer |
| ![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white) | `latest` | Containerized deployment *(optional)* |

---

### 💻 Option 1: Local Development (Service-by-Service)

#### Step 1 — Clone the Repository

```bash
git clone https://github.com/saktiswarupmishra/IPL-Nexus-AI.git
cd IPL-Nexus-AI
```

#### Step 2 — Configure Environment Variables

Create a `.env` file in the project root:

```env
# Database
MONGODB_URL=mongodb://localhost:27017/ipl_nexus
DATABASE_NAME=ipl_nexus
REDIS_URL=redis://localhost:6379

# Authentication
JWT_SECRET=ipl-nexus-super-secret-key-2025
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440

# AI Service (Optional: falls back to rule-based logic if empty)
GEMINI_API_KEY=your-gemini-api-key-here

# ML Operations
MLFLOW_TRACKING_URI=http://localhost:5000
```

#### Step 3 — Setup Backend

```bash
# Create and activate virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# Install backend dependencies
pip install -r backend/requirements.txt
```

#### Step 4 — Seed the Database

> ⚠️ Make sure MongoDB is running locally before this step.

```bash
# Imports 1,200+ matches and 280,000+ deliveries (synthetic data 2008-2025)
python -m data_pipeline.seed_data
```

#### Step 5 — Setup ML Service

```bash
# Install ML requirements
pip install -r ml_service/requirements.txt

# Train the ML models (generates .pkl/.joblib files)
cd ml_service
python -m app.train
cd ..
```

#### Step 6 — Setup AI Service

```bash
pip install -r ai_service/requirements.txt
```

#### Step 7 — Setup Frontend

```bash
cd frontend
npm install
cd ..
```

#### Step 8 — Start All Services

Open **4 separate terminals** and run one command in each:

| Terminal | Service | Command | URL |
|----------|---------|---------|-----|
| 1️⃣ | **FastAPI Backend** | `cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload` | `http://localhost:8000` |
| 2️⃣ | **ML Service** | `cd ml_service && uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload` | `http://localhost:8001` |
| 3️⃣ | **AI Service** | `cd ai_service && uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload` | `http://localhost:8002` |
| 4️⃣ | **React Frontend** | `cd frontend && npm run dev` | `http://localhost:3000` |

<br/>

> 🎉 **Open `http://localhost:3000` in your browser to use the app!**

---

### 🐳 Option 2: Docker Containerized Deployment

> This is the **recommended** way to run the entire stack with a single command.

Ensure **Docker Desktop** is running on your machine.

```bash
# 1. Clone the repository
git clone https://github.com/saktiswarupmishra/IPL-Nexus-AI.git
cd IPL-Nexus-AI

# 2. Build and start all 7 containers (Backend, Frontend, ML, AI, MongoDB, Redis, MLflow)
docker-compose up --build -d
```

Wait for all containers to become healthy, then seed the data:

```bash
# 3. Seed the database (inside the running backend container)
docker-compose exec backend python -m data_pipeline.seed_data

# 4. Train the ML models (inside the running ML container)
docker-compose exec ml-service python -m app.train
```

| Service | URL |
|---------|-----|
| 🌐 **Frontend Dashboard** | `http://localhost:80` |
| ⚡ **Backend API** | `http://localhost:8000` |
| 📚 **API Docs (Swagger)** | `http://localhost:8000/docs` |
| 🧠 **ML Service** | `http://localhost:8001` |
| 🤖 **AI Service** | `http://localhost:8002` |
| 📈 **MLflow Dashboard** | `http://localhost:5000` |

#### Docker Container Overview

```bash
docker-compose ps
```

```
NAME                    IMAGE                  PORTS
ipl-nexus-mongodb       mongo:7                0.0.0.0:27017→27017
ipl-nexus-redis         redis:7-alpine         0.0.0.0:6379→6379
ipl-nexus-backend       ipl-nexus-backend      0.0.0.0:8000→8000
ipl-nexus-ml            ipl-nexus-ml           0.0.0.0:8001→8001
ipl-nexus-ai            ipl-nexus-ai           0.0.0.0:8002→8002
ipl-nexus-frontend      ipl-nexus-frontend     0.0.0.0:80→80
ipl-nexus-mlflow        mlflow:v2.16.0         0.0.0.0:5000→5000
```

#### Useful Docker Commands

```bash
# View logs for a specific service
docker-compose logs -f backend

# Stop all containers
docker-compose down

# Stop and remove all data volumes
docker-compose down -v

# Rebuild a specific service
docker-compose up --build -d backend
```

---

## 🧪 Running Tests

### Backend Tests

```bash
cd backend
pip install pytest pytest-asyncio httpx
python -m pytest tests/ -v --tb=short
```

### Frontend Build Verification

```bash
cd frontend
npm run build
```

---

## 📡 API Documentation

Once the backend is running, visit **http://localhost:8000/docs** for the interactive Swagger UI.

### 🔐 Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register a new user |
| `POST` | `/api/auth/login` | Authenticate user & get JWT |
| `GET` | `/api/auth/me` | Get current user profile |
| `POST` | `/api/auth/refresh` | Refresh JWT token |

### 📊 Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/analytics/dashboard` | Dashboard overview data |
| `GET` | `/api/analytics/teams` | All teams with stats |
| `GET` | `/api/analytics/teams/{name}` | Detailed team analysis |
| `GET` | `/api/analytics/players` | Top batsmen & bowlers |
| `GET` | `/api/analytics/players/{name}` | Player detailed stats |
| `GET` | `/api/analytics/venues` | Venue statistics |
| `GET` | `/api/analytics/venues/{name}` | Venue detailed stats |
| `GET` | `/api/analytics/toss-impact` | Toss impact analysis |
| `GET` | `/api/analytics/powerplay` | Powerplay performance |
| `GET` | `/api/analytics/death-overs` | Death overs analysis |
| `GET` | `/api/analytics/head-to-head?team1=CSK&team2=MI` | Head-to-head comparison |

### 🧠 Predictions

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/predict/match-winner` | ML match winner prediction |
| `POST` | `/api/predict/win-probability` | Live win probability calculator |
| `GET` | `/api/predict/models` | List available ML models |

### 🏆 Recommendations

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/recommend/fantasy-xi` | Fantasy XI recommendation |
| `POST` | `/api/recommend/captain` | Best captain pick |
| `POST` | `/api/recommend/vice-captain` | Vice-captain pick |
| `GET` | `/api/recommend/similar-players/{name}` | Similar players finder |

### 🤖 AI Features

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/ai/chat` | AI chatbot conversation |
| `POST` | `/api/ai/nlq` | Natural language query |
| `POST` | `/api/ai/commentary` | AI-generated commentary |
| `GET` | `/api/ai/insights` | Automated insights |
| `POST` | `/api/ai/report` | Generate report |

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | `mongodb://localhost:27017/ipl_nexus` | MongoDB connection string |
| `DATABASE_NAME` | `ipl_nexus` | Database name |
| `REDIS_URL` | `redis://localhost:6379` | Redis connection string |
| `JWT_SECRET` | — | Secret key for JWT signing |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `JWT_EXPIRATION_MINUTES` | `1440` | Token expiry (24 hours) |
| `GEMINI_API_KEY` | — | Google Gemini API key *(optional)* |
| `MLFLOW_TRACKING_URI` | `http://localhost:5000` | MLflow tracking server URL |
| `ML_SERVICE_URL` | `http://localhost:8001` | ML service internal URL |
| `AI_SERVICE_URL` | `http://localhost:8002` | AI service internal URL |

---

## 🔄 CI/CD Pipeline

The project includes a fully automated **GitHub Actions** pipeline:

```mermaid
graph LR
    A[Push to main/develop] --> B[Backend Tests]
    A --> C[Frontend Build]
    A --> D[ML Service Tests]
    B & C & D --> E[Build Docker Images]
    E --> F[Push to GHCR]
    F --> G[Deploy to Staging K8s]
```

| Job | Description | Status |
|-----|-------------|--------|
| **Backend Tests** | pytest with MongoDB service container | ✅ |
| **Frontend Build** | TypeScript compile + Vite build | ✅ |
| **ML Service Tests** | pytest for ML endpoints | ✅ |
| **Docker Build** | Multi-service matrix build & push to GHCR | 🔒 `main` only |
| **Deploy to Staging** | Kubernetes deployment | 🔒 `main` only |

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

### ⭐ Star this repo if you found it useful!

<br/>

Made with ❤️ by [Sakti Swarup Mishra](https://github.com/saktiswarupmishra)

<br/>

[![GitHub followers](https://img.shields.io/github/followers/saktiswarupmishra?style=social)](https://github.com/saktiswarupmishra)
[![GitHub stars](https://img.shields.io/github/stars/saktiswarupmishra/IPL-Nexus-AI?style=social)](https://github.com/saktiswarupmishra/IPL-Nexus-AI)

</div>
]]>
