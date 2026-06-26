# 🏏 IPL Nexus — Intelligence Hub

### Production-Grade Cricket Analytics & AI Platform

<div align="center">

[![Languages Used](https://skillicons.dev/icons?i=python,js,html,css,mongodb,docker,githubactions)](https://skillicons.dev)

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://mongodb.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

**A comprehensive, multi-service IPL analytics platform with ML predictions, AI chatbot, fantasy recommendations, and real-time dashboards — built with the FARM stack.**

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [API Docs](#-api-documentation)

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
    A[React Frontend :5173] --> B[FastAPI Backend :8000]
    B --> C[MongoDB :27017]
    B --> D[Redis :6379]
    B --> E[ML Service :8001]
    B --> F[AI Service :8002]
    E --> C
    F --> C
    E --> G[MLflow :5000]
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **Node.js 20+**
- **MongoDB 7+** (Ensure MongoDB local service is running)
- **Redis 7+** (Ensure Redis local service is running)
- **Docker & Docker Compose** (Optional, for containerized run)

---

### 💻 Option 1: Local Development (Service-by-Service)

#### 1. Setup Backend
```bash
# Navigate to workspace root
cd ipl-nexus

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate          # Windows
source venv/bin/activate         # Linux/Mac

# Install backend dependencies
pip install -r backend/requirements.txt
```

#### 2. Seed the Database
```bash
# Run data seeder script to import 1,200+ matches and 280,000+ deliveries
python -m data_pipeline.seed_data
```

#### 3. Setup and Train ML Service
```bash
# Install ML requirements
pip install -r ml_service/requirements.txt

# Run the ML model training script to compile and persist model files
cd ml_service
python -m app.train
cd ..
```

#### 4. Setup AI Service
```bash
# Install AI service requirements
pip install -r ai_service/requirements.txt
```

#### 5. Configure Environment Variables
Create a `.env` file in the root directory:
```env
MONGODB_URL=mongodb://localhost:27017/ipl_nexus
DATABASE_NAME=ipl_nexus
JWT_SECRET=ipl-nexus-super-secret-key-2025
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=1440
GEMINI_API_KEY=your-gemini-api-key-here # Optional: falls back to rule-based logic if empty
MLFLOW_TRACKING_URI=http://localhost:5000
```

#### 6. Start the Services
Start each service in a separate terminal:

*   **FastAPI Backend (Port 8000)**:
    ```bash
    cd backend
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```
*   **ML Service (Port 8001)**:
    ```bash
    cd ml_service
    uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
    ```
*   **AI Service (Port 8002)**:
    ```bash
    cd ai_service
    uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
    ```
*   **React Frontend (Port 5173)**:
    ```bash
    cd frontend
    npm install
    npm run dev
    ```

Open **http://localhost:5173** to view the app!

---

### 🐳 Option 2: Docker Containerized Deployment

Ensure Docker Desktop is running on your machine.

```bash
# 1. Build and boot all containers
docker-compose up --build -d

# 2. Seed the database inside the running backend container
docker-compose exec backend python -m data_pipeline.seed_data

# 3. Train the ML predictor model inside the running ML container
docker-compose exec ml-service python -m app.train

# 4. Access the frontend dashboard at http://localhost:80
```

---

## 📡 API Documentation

Once the backend is running, visit **http://localhost:8000/docs** for the interactive Swagger UI.

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register a new user |
| `POST` | `/api/auth/login` | Authenticate user |
| `GET` | `/api/analytics/dashboard` | Dashboard overview data |
| `GET` | `/api/analytics/teams` | All teams with stats |
| `GET` | `/api/analytics/teams/{name}` | Detailed team analysis |
| `GET` | `/api/analytics/players` | Top batsmen & bowlers |
| `GET` | `/api/analytics/venues` | Venue statistics |
| `GET` | `/api/analytics/toss-impact` | Toss impact analysis |
| `GET` | `/api/analytics/powerplay` | Powerplay performance |
| `GET` | `/api/analytics/death-overs` | Death overs analysis |
| `POST` | `/api/predict/match-winner` | ML match prediction |
| `POST` | `/api/predict/win-probability` | Live win probability calculator |
| `POST` | `/api/recommend/fantasy-xi` | Fantasy XI recommendation |
| `POST` | `/api/ai/chat` | AI chatbot conversation |
| `POST` | `/api/ai/nlq` | Natural language query |
| `GET` | `/api/ai/insights` | Automated insights |
| `POST` | `/api/ai/report` | Generate report |
