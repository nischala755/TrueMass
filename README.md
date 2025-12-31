# TrueMass - Mass Balance Evaluation System

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.109-green.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/SQLite-3-lightgrey.svg" alt="SQLite">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

A systematic, decision-driven mass balance evaluation system for forced degradation studies in pharmaceutical development.

## 🎯 Overview

TrueMass integrates multiple mass balance models—including **SMB**, **AMB**, **AMBD**, **RMB**, and **RMBD**—and evaluates them simultaneously rather than in isolation. This unified framework enables consistent, objective, and regulatory-aligned decision-making.

## ✨ Features

- **5 Mass Balance Models** calculated simultaneously
- **Rule-based Interpretation Engine** with actionable recommendations
- **Premium Dashboard** with real-time visualizations
- **Comparative Analysis** across stress conditions
- **Method Performance Scoring** (0-100 scale)
- **SQLite Database** with realistic mock data

## 📊 Mass Balance Models

| Model | Formula | Purpose |
|-------|---------|---------|
| **SMB** | API% + ΣDegradants% | Simple recovery check |
| **AMB** | (Recovered / Theoretical) × 100 | Absolute recovery |
| **AMBD** | 100% - AMB% | Missing mass quantification |
| **RMB** | (Final API / Initial API) × 100 | Relative stability |
| **RMBD** | 100% - RMB% | Relative loss quantification |

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/nischala755/TrueMass.git
cd TrueMass

# Install dependencies
cd backend
pip install -r requirements.txt

# Run the application
python main.py
```

### Access the Application

- **Dashboard**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Studies**: http://localhost:8000/studies
- **Analysis**: http://localhost:8000/analysis

## 📁 Project Structure

```
TrueMass/
├── backend/
│   ├── main.py           # FastAPI application
│   ├── models.py         # Mass balance calculations
│   ├── database.py       # SQLite operations
│   ├── mock_data.py      # Demo data generator
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── index.html        # Dashboard
│   ├── analysis.html     # Analysis view
│   ├── studies.html      # Study management
│   ├── reports.html      # Report generation
│   ├── css/styles.css    # Premium styling
│   └── js/
│       ├── api.js        # API client
│       ├── charts.js     # Chart.js configs
│       └── dashboard.js  # Dashboard logic
└── README.md
```

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/dashboard/stats` | GET | Dashboard statistics |
| `/api/studies` | GET/POST | List/Create studies |
| `/api/studies/{id}` | GET | Study details |
| `/api/samples` | POST | Create sample |
| `/api/analyze` | POST | Run analysis |
| `/api/results/{id}` | GET | Analysis results |
| `/api/recommendations/{id}` | GET | AI recommendations |
| `/api/calculate` | POST | Direct calculation |

## 📈 Screenshots

The application features:
- Real-time statistics dashboard
- Interactive Chart.js visualizations
- Mass balance comparison charts
- Radar performance indicators
- Status distribution analysis
- Actionable recommendations panel

## 🧪 Demo Data

The application auto-seeds with 6 pharmaceutical studies:
- Amlodipine Besylate
- Metformin HCl
- Atorvastatin Calcium
- Omeprazole
- Lisinopril
- Experimental Compound X

## 🎨 Tech Stack

- **Backend**: FastAPI, Python 3.11+, SQLite3
- **Frontend**: HTML5, CSS3, Vanilla JS, Chart.js
- **Database**: SQLite with auto-seeding

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a PR.

---

<p align="center">Built for Healthcare Hackathon 2024</p>
