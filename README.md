<div align="center">

# AeroTrace A(Q)I
**Real-Time Geospatial Air Quality Forensic Attribution Engine**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16--PostGIS3.4-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

</div>

---

## 🌐 Live & Local Environments

- **Prototype Preview (Render Free Tier):** [https://aqi-dashboard-pxpo.onrender.com/](https://aqi-dashboard-pxpo.onrender.com/) *(Note: Render free instances spin down when idle; please allow 30–60s for initial wakeup).*
- **Full Integrated Production Environment:** Run locally via `start_dev.bat` or Docker Compose (includes real-time CPCB/WAQI/OWM polling, PostGIS spatial wind-cone tracing, `IsolationForest` ML anomaly detection, and Google Gemini LLM dispatches).

---

## 📑 Table of Contents
- [About the Project](#-about-the-project)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [System Architecture & Data Flow](#-system-architecture--data-flow)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Usage](#-usage)
- [Contributing](#-contributing)
- [License](#-license)
- [Authors](#-authors)

---

## 🌍 About the Project

**AeroTrace A(Q)I** is a high-performance, real-time geospatial forensic engine designed to identify and attribute the exact sources of acute air pollution spikes. Instead of merely reporting bad air quality, AeroTrace combines live telemetry from environmental monitors with real-time meteorological data, ML anomaly detection, and geospatial analysis to answer the critical question: *"Where is this pollution coming from right now, and what is causing it?"*

It empowers municipal corporations, environmental regulators, and public health officials with automated, actionable intelligence for immediate enforcement and mitigation.

---

## ✨ Key Features

- **Multi-API Data Ingestion:** Synchronously polls CPCB CAAQMS (`data.gov.in`), WAQI, and OpenWeatherMap Air Pollution feeds.
- **Consensus Averaging & Micro-Climate Scaling:** Merges multi-source pollutant readings ($\text{PM}_{2.5}, \text{PM}_{10}, \text{NO}_2, \text{SO}_2, \text{CO}, \text{O}_3$) and applies station-specific urban micro-climate scaling factors to accurately evaluate Indian CPCB NAQI values.
- **ML Anomaly Detection:** Utilizes `IsolationForest` machine learning to differentiate genuine pollution spikes from normal diurnal traffic curves.
- **Upwind Pasquill-Gifford Spatial Wind-Cone Tracing:** Projects live wind vectors from OpenWeatherMap over PostGIS geometry types (`ST_DWithin`, `ST_Intersects`) to filter upwind sources.
- **Dynamic OSM Source Discovery:** Queries OpenStreetMap via Overpass API to discover industrial zones, active construction sites, 4-lane traffic corridors, and waste disposal sites.
- **Google Gemini Multilingual Dispatch:** Automatically generates 2-sentence enforcement advisories in English (`en`), Hindi (`hi`), and Marathi (`mr`) powered by Google Gemini API.

---

## 🛠 Tech Stack

**Frontend:**
- React 18 (Vite)
- Leaflet.js & React-Leaflet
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

## 🏗 System Architecture & Data Flow

```mermaid
flowchart TD
    classDef orange fill:#e76f51,stroke:#264653,stroke-width:1.5px,color:#ffffff
    classDef blue fill:#457b9d,stroke:#1d3557,stroke-width:1.5px,color:#ffffff
    classDef green fill:#52b788,stroke:#1b4332,stroke-width:1.5px,color:#ffffff
    classDef teal fill:#2a9d8f,stroke:#1d3557,stroke-width:1.5px,color:#ffffff
    classDef purple fill:#7b2cbf,stroke:#3c096c,stroke-width:1.5px,color:#ffffff
    classDef gold fill:#e9c46a,stroke:#264653,stroke-width:1.5px,color:#1d3557

    subgraph S1["1. MULTI-SOURCE INGESTION LAYER"]
        CPCB["CPCB CAAQMS Feed (data.gov.in)"]
        WAQI["WAQI Real-Time Feed"]
        OWM_AIR["OpenWeatherMap Air Pollution API"]
        OWM_WX["OpenWeatherMap Weather & Wind Vectors"]
    end

    subgraph S2["2. DATA CONVERGENCE & CPCB NAQI CALCULATION"]
        CONSENSUS["Consensus Averaging Engine (PM2.5, PM10, NO2, SO2, CO, O3)"]
        SCALING["Urban Micro-Environmental Scaling"]
        NAQI["Indian CPCB NAQI Sub-Index Engine"]
    end

    subgraph S3["3. ANOMALY DETECTION ENGINE"]
        SPIKE["Spike Detector"]
        ML_MODEL["IsolationForest ML Model (Ngrok ML Service)"]
    end

    subgraph S4["4. GEOSPATIAL FORENSIC ATTRIBUTION ENGINE"]
        WIND_CONE["Pasquill-Gifford Plume Wind-Cone Modeling"]
        POSTGIS[("PostgreSQL + PostGIS Spatial Engine")]
        OVERPASS["OpenStreetMap Overpass API (Dynamic Source Discovery)"]
        CHEM_MATCH["Chemical Fingerprint & Operational Schedule Matcher"]
    end

    subgraph S5["5. ACTIONABLE INTELLIGENCE GENERATION"]
        CONFIDENCE["Confidence Scoring & Ambiguity Detection"]
        GEMINI["Google Gemini LLM Engine (en / hi / mr Dispatches)"]
    end

    subgraph S6["6. PRESENTATION & INTERVENTION DASHBOARD"]
        VITE["React / Vite Dashboard & Leaflet Map"]
        ACTION_CTR["Forensic Action Center & Enforcement Panel"]
    end

    CPCB --> CONSENSUS
    WAQI --> CONSENSUS
    OWM_AIR --> CONSENSUS
    OWM_WX --> WIND_CONE

    CONSENSUS --> SCALING --> NAQI --> SPIKE
    SPIKE <-->|Anomaly / Threshold Check| ML_MODEL
    SPIKE -->|Trigger Attribution| WIND_CONE

    WIND_CONE <-->|Upwind Spatial Intersect| POSTGIS
    POSTGIS <-->|Dynamic Source Discovery| OVERPASS
    POSTGIS --> CHEM_MATCH --> CONFIDENCE

    CONFIDENCE --> GEMINI --> VITE
    SPIKE -->|Real-time REST & WebSocket| VITE --> ACTION_CTR

    class CPCB,WAQI,OWM_AIR,OWM_WX,VITE,ACTION_CTR orange
    class CONSENSUS,SCALING,NAQI,SPIKE,CHEM_MATCH,CONFIDENCE blue
    class POSTGIS green
    class OVERPASS teal
    class ML_MODEL,GEMINI purple
```


---

## 🚀 Getting Started

Follow these steps to set up the project locally.

### Prerequisites
- Node.js v18+
- Python 3.10+
- Docker & Docker Desktop

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/priyamanna13/AeroTrace.git
   cd AeroTrace
   ```

2. **Start the Database Container**
   ```bash
   docker compose up -d db
   ```

3. **Install Backend Dependencies & Seed Database**
   ```bash
   pip install -r requirements.txt
   python db/seed_data.py
   ```

4. **Start the Backend & Frontend Services**
   - **Windows:** Double-click `start_dev.bat` from the root directory.
   - **Manual Execution:**
     ```bash
     # Terminal 1: FastAPI Backend
     python -m uvicorn api.main:app --reload --port 8000

     # Terminal 2: Frontend
     cd frontend && npm install && npm run dev
     ```

---

## 🔐 Environment Variables

Create a `.env` file in the root directory:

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

**Priya Manna** — [@priyamanna13](https://github.com/priyamanna13)  
**Adarsh Maurya** — [@adarsh130905maurya](https://github.com/adarsh130905maurya)  
**Anish Maurya** — [@anish76948](https://github.com/anish76948)  
