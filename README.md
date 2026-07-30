# CyberShield AI — AI-Based Cyber Threat Detection System

![CyberShield AI Banner](https://img.shields.io/badge/AI-Cyber%20Threat%20Detection-00d4ff?style=for-the-badge&logo=shield&logoColor=white)
![Tech Stack](https://img.shields.io/badge/Stack-React%20%7C%20FastAPI%20%7C%20Scikit--Learn%20%7C%20SQLite-00ff88?style=for-the-badge)

A modern, full-stack, real-time Cyber Threat Detection System powered by Machine Learning. The system monitors network traffic, classifies cyber attack types with high precision, calculates threat severity scores, and streams real-time analysis to an interactive cybersecurity dashboard.

---

## 🌟 Key Features

- **🔒 Secure Admin Authentication**: JWT bearer tokens with bcrypt password hashing and session management.
- **⚡ Real-Time Network Traffic Monitoring**: Live WebSocket stream (`/ws/traffic`) simulating continuous packet inspection.
- **🤖 AI-Based Threat Detection**: Ensemble ML pipeline utilizing **Random Forest**, **XGBoost**, **LightGBM**, and **Isolation Forest** (for zero-day anomaly detection).
- **🎯 9 Classification Categories**:
  - `Normal` (Safe Traffic)
  - `DDoS`
  - `BruteForce`
  - `SQLInjection`
  - `Malware`
  - `Ransomware`
  - `Phishing`
  - `PortScan`
  - `Botnet`
- **📊 Threat Severity Scoring**: Categorizes threats dynamically into **Low**, **Medium**, **High**, and **Critical**.
- **📈 Interactive Live Dashboard**:
  - Total Network Packets Counter
  - Safe Traffic Metric
  - Threats Detected Count
  - High-Risk & Critical Attack Indicators
  - Attack Type Distribution (Doughnut Chart)
  - Threat Trends (7-Day Time Series Chart)
  - Source IP Analysis (Top Attacker Bar Chart)
  - Destination Port Analysis (Target Port Polar Chart)
  - Real-time Packet Streaming Feed with visual flash animations
- **🔔 Alert Notification System**: Filterable alert log with unread counts and single/bulk mark-as-read options.
- **🔍 Search & Filter Threat Log**: Search by IP, protocol, or attack type, filter by severity, with clean pagination.
- **🎨 Modern Cybersecurity UI**: Dark theme (`#060a14`) with glowing electric blue (`#00d4ff`) and neon green (`#00ff88`) accents, smooth micro-animations, glassmorphism cards, and responsive layouts.

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: React 18 + Vite
- **Routing**: React Router v6
- **Styling**: Custom Vanilla CSS (Design Tokens, Glassmorphism, Responsive Grid)
- **Charts**: Chart.js + `react-chartjs-2`
- **Icons**: Lucide React
- **HTTP Client**: Axios with JWT Interceptors
- **Real-Time**: WebSockets Hook

### Backend
- **Framework**: Python FastAPI
- **Web Server**: Uvicorn
- **ORM / Database**: SQLAlchemy + SQLite (or MySQL)
- **Security**: PyJWT, Passlib (bcrypt), HTTPBearer
- **Real-Time**: FastAPI WebSockets (`/ws/traffic`)

### Machine Learning
- **Libraries**: `scikit-learn`, `xgboost`, `lightgbm`, `pandas`, `numpy`
- **Models**:
  - **Random Forest Classifier**: Primary multi-class attack classifier
  - **XGBoost Classifier**: Gradient boosted ensemble classifier
  - **LightGBM Classifier**: Speed-optimized tree model
  - **Isolation Forest**: Anomaly detector for zero-day threat scoring

---

## 📁 Directory Structure

```
AI-cyber Threat/
├── database/
│   └── schema.sql              # Database schema & indexes
│
├── ml_model/
│   ├── generate_data.py        # Synthetic network dataset generator
│   ├── train.py                # Model training script for RF, XGB, LGBM & IsoForest
│   ├── requirements.txt        # ML dependencies
│   └── models/                 # Saved pickle model artifacts
│
├── backend/
│   ├── app/
│   │   ├── api/                # FastAPI routes (auth, dashboard, threats, reports, alerts, ws)
│   │   ├── core/               # Configuration, JWT security & DB session
│   │   ├── ml/                 # ML inference engine with fallback rules
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   └── services/           # Threat simulation & aggregation services
│   ├── main.py                 # FastAPI application entry point
│   ├── seed_db.py              # Historical database seeder (2000+ packets)
│   ├── requirements.txt        # Backend dependencies
│   └── .env                    # Environment variables
│
└── frontend/
    ├── src/
    │   ├── api/                # Axios service layer
    │   ├── components/         # KPICard, LiveFeed, Navbar, Sidebar, Badges, Charts
    │   ├── context/            # AuthContext
    │   ├── hooks/              # useWebSocket hook
    │   ├── pages/              # Login, Dashboard, Threats, Reports, Alerts
    │   ├── App.jsx             # Router & app layout
    │   ├── index.css           # Global design system & tokens
    │   └── main.jsx            # React root
    ├── index.html
    └── package.json
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Node.js**: v18+
- **Python**: v3.9+

---

### Step 1: Set Up Backend & Machine Learning

1. Navigate to the project root:
   ```bash
   cd "AI-cyber Threat"
   ```

2. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. Generate sample ML training dataset:
   ```bash
   python ml_model/generate_data.py
   ```

4. Train the ML models:
   ```bash
   python ml_model/train.py
   ```

5. Seed the database with 2,000 historical network packets and threats:
   ```bash
   python backend/seed_db.py
   ```

6. Start the FastAPI server:
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```
   *FastAPI Interactive API Documentation available at: `http://localhost:8000/docs`*

---

### Step 2: Set Up & Run Frontend

1. Open a new terminal window and navigate to the frontend directory:
   ```bash
   cd "AI-cyber Threat/frontend"
   ```

2. Install NPM packages (if not already installed):
   ```bash
   npm install
   ```

3. Start the Vite dev server:
   ```bash
   npm run dev
   ```

4. Open your browser and navigate to: `http://localhost:5173`

---

## 🔑 Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| **Admin** | `admin` | `CyberAdmin@2024` |

---

## 📡 API Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/login` | Secure JWT Login |
| `GET` | `/auth/me` | Current user profile |
| `GET` | `/dashboard/stats` | KPI aggregate metrics |
| `POST` | `/dashboard/simulate` | Trigger single packet simulation |
| `GET` | `/threats` | List threats (supports `search`, `attack_type`, `severity`, `page`) |
| `POST` | `/threats/predict` | Manual ML model inference for custom packet payload |
| `PATCH` | `/threats/{id}/resolve` | Mark threat as resolved |
| `GET` | `/reports/attack-distribution` | Attack type distribution counts |
| `GET` | `/reports/trend` | Time series trend data (`days` parameter) |
| `GET` | `/reports/top-ips` | Top attacker source IPs |
| `GET` | `/reports/top-ports` | Most targeted destination ports |
| `GET` | `/alerts` | List alerts (supports `unread_only=true`) |
| `PATCH` | `/alerts/{id}/read` | Mark single alert as read |
| `PATCH` | `/alerts/mark-all-read` | Mark all alerts as read |
| `WS` | `/ws/traffic` | WebSocket real-time live traffic stream |

---

## 🛡️ License

Built for Demonstration & Research — AI Cyber Threat Detection System.
