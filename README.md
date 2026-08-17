<div align="center">

# AeroTrace A(Q)I
**Real-Time Geospatial Air Quality Forensic Attribution Engine**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=for-the-badge)](http://makeapullrequest.com)

</div>

## 🌐 Deployed Link

**[https://aqi-dashboard-pxpo.onrender.com/](https://aqi-dashboard-pxpo.onrender.com/)**

> ⚠️ Hosted on Render's free tier — the backend may take 30-60 seconds to spin up on first load if it has been idle.


## 📑 Table of Contents
- [About the Project](#-about-the-project)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [System Architecture](#-system-architecture)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Usage](#-usage)
- [Contributing](#-contributing)
- [License](#-license)
- [Authors](#-authors)

---

## 🌍 About the Project

**AeroTrace A(Q)I** is a high-performance, real-time geospatial forensic engine designed to identify and attribute the exact sources of acute air pollution spikes. Instead of merely reporting bad air quality, AeroTrace combines live telemetry from environmental monitors with real-time meteorological data, ML anomaly detection, and geospatial analysis to answer the critical question: *"Where is this pollution coming from right now, and what is causing it?"*

It is built to empower municipal corporations, environmental regulators, and public health officials with automated, actionable intelligence for immediate enforcement and mitigation.

---

## ✨ Key Features

- **Live Telemetry & ML Anomaly Detection:** Continuously ingests data from CPCB, WAQI, and OpenWeatherMap Air APIs, utilizing `IsolationForest` ML anomaly detection to distinguish genuine spikes from normal diurnal variations.
- **Geospatial Wind Cone Filtering:** Utilizes PostGIS spatial indexing (`ST_DWithin`, `ST_Intersects`) and Pasquill-Gifford stability models to dynamically calculate upwind trajectories and filter potential emission sources within the direct path of the wind.
- **Chemical Fingerprint Matching:** Analyzes pollutant ratios (e.g., PM2.5/PM10, CO/NO2, SO2/NO2) to match the spike against known emission profiles (vehicular exhaust, industrial combustion, construction dust, waste burning).
- **Google Gemini Multilingual Dispatch:** Generates dynamic, 2-sentence enforcement advisories in English (`en`), Hindi (`hi`), and Marathi (`mr`) powered by Google Gemini API.
- **Automated Forensic Action Center:** Dispatches actionable intelligence, calculates confidence scores, and recommends immediate enforcement actions (deploying inspectors, water sprinklers, site notices).

---

## 🛠 Tech Stack

**Frontend:**
- React (Vite)
- Leaflet.js
- Tailwind CSS
- GSAP & Recharts

**Backend & AI/ML:**
- Python 3.10+
- FastAPI
- Google Gemini API (`google-generativeai`)
- Scikit-Learn (`IsolationForest`)
- APScheduler

**Database & Geospatial:**
- PostgreSQL 16 + PostGIS 3.4
- SQLAlchemy / GeoAlchemy2

**DevOps & External APIs:**
- Docker & Docker Compose
- Overpass API (OpenStreetMap)
- CPCB CAAQMS, WAQI, OpenWeatherMap

---

## 🏗 System Architecture

```mermaid
graph TD
    A[React/Vite Dashboard] <-->|WebSocket / REST| B(FastAPI Backend Engine)
    B -->|1. Ingest Telemetry| C[External APIs: CPCB, WAQI, OWM Air]
    B -->|2. ML Anomaly Detection| M[IsolationForest / Ngrok ML Service]
    B -->|3. Upwind Trajectory Query| E[PostgreSQL + PostGIS & Overpass API]
    B -->|4. Multilingual Dispatch| G[Google Gemini LLM Engine]
    B -->|5. Broadcast Alert| A
```

---

## 🚀 Getting Started

Follow these steps to set up the project locally.

### Prerequisites
- Node.js v18+
- Python 3.10+
- Docker & Docker Compose (Docker Desktop)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/priyamanna13/AeroTrace.git
   cd AeroTrace
   ```

2. **Start the Database**
   ```bash
   # Starts the PostGIS container in the background
   docker compose up -d db
   ```

3. **Install Backend Dependencies & Seed Data**
   ```bash
   pip install -r requirements.txt
   python db/seed_data.py
   ```

4. **Start the FastAPI Backend**
   ```bash
   python -m uvicorn api.main:app --reload --port 8000
   ```

5. **Start the Background Scheduler** (In a new terminal)
   ```bash
   python scheduler/scheduler.py
   ```

6. **Start the Frontend** (In a new terminal)
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

> 💡 **Windows Users:** Simply double-click `start_dev.bat` from the root directory to launch all services automatically!

---

## 🔐 Environment Variables

Create a `.env` file in the root directory and configure the following variables:

```env
# Database Configuration
POSTGRES_USER=aqi
POSTGRES_PASSWORD=aqi_pass
POSTGRES_DB=aqi
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Third-Party APIs
OWM_API_KEY=your_openweathermap_api_key
CPCB_API_KEY=your_cpcb_api_key
WAQI_API_KEY=your_waqi_api_key

# AI & ML Integration
GEMINI_API_KEY=your_google_gemini_api_key
ML_MODEL_URL=https://vocalize-oncoming-wolf.ngrok-free.dev
```

---

## 💻 Usage

Once all services are running:
1. Open your browser and navigate to `http://localhost:5173`.
2. Monitor real-time air quality feeds and map layers for Pune monitoring stations.
3. Click **"Trigger Spike Simulation"** to simulate an acute pollution spike.
4. Review upwind plume trajectory, chemical fingerprint matching, and dynamic Google Gemini dispatches in English, Hindi, and Marathi in the **Forensic Action Center**.

---

## 🤝 Contributing

Contributions make the open-source community an incredible place to learn, inspire, and create. Any contributions are **greatly appreciated**.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 👨‍💻 Authors

**Priya Manna**
- GitHub: [@priyamanna13](https://github.com/priyamanna13)

**Adarsh Maurya**
- GitHub: [@adarsh130905maurya](https://github.com/adarsh130905maurya)

**Anish Maurya**
- GitHub: [@anish76948](https://github.com/anish76948)
