# TriVestIQ: Intelligent Financial Analytics & Multi-Factor Stock Prediction Platform

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15.0%2B-black.svg)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.0-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-blue.svg)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-38B2AC.svg)](https://tailwindcss.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-FF6F00.svg)](https://tensorflow.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-black.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**TriVestIQ** is an end-to-end intelligent financial analytics and multi-horizon stock price forecasting platform. By bridging the gap between quantitative deep learning, derivatives market positioning, and corporate ecosystem sentiment analysis, TriVestIQ offers multi-day stock price predictions alongside live sector monitoring, financial news feeds, and responsive portfolio tracking.

---

## 📌 Table of Contents

- [System Architecture](#-system-architecture)
- [Key Features](#-key-features)
- [Prediction Methodology](#-prediction-methodology)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup (Flask API)](#1-backend-setup-flask-api)
  - [Frontend Setup (Next.js Dashboard)](#2-frontend-setup-nextjs-dashboard)
- [API Reference](#-api-reference)
- [Environment Configuration](#-environment-configuration)
- [Supported Equities & Indices](#-supported-equities--indices)
- [Disclaimer](#-disclaimer)
- [License](#-license)

---

## 🏛 System Architecture

TriVestIQ separates concern into a high-performance **Next.js 15 App Router** frontend and a modular **Flask RESTful API** backend backed by TensorFlow, NLTK/FinBERT, and real-time market data providers.

```text
+-------------------------------------------------------------------------+
|                        Next.js 15 Frontend                              |
|           (React 19, TypeScript, Tailwind CSS, Recharts, Radix UI)       |
+------------------------------------+------------------------------------+
                                     | REST JSON APIs (CORS Enabled)
                                     v
+-------------------------------------------------------------------------+
|                         Flask REST API Backend                          |
|             (Modular Blueprints: Prediction, Dashboard, Watchlist)      |
+------------------+---------------------+--------------------+-----------+
                   |                     |                    |
                   v                     v                    v
        +--------------------+ +--------------------+ +--------------------+
        | Multi-Step LSTM    | | Derivatives Engine | | NLP Sentiment      |
        | Deep Learning      | | (Upstox / yfinance)| | (FinBERT + VADER)  |
        | 60-Day Lookback    | | PCR, IV, Futures   | | News & Ecosystem   |
        +----------+---------+ +---------+----------+ +---------+----------+
                   |                     |                      |
                   +---------------------+----------------------+
                                         |
                                         v
                         +-------------------------------+
                         | Hybrid Factor Boosting Layer  |
                         | (Decaying Multi-Factor Model) |
                         +---------------+---------------+
                                         |
                                         v
                         +-------------------------------+
                         |  Forecast: High, Low, Close,  |
                         |  Expected Return %, Confidence|
                         +-------------------------------+
```

---

## ✨ Key Features

1. **Multi-Horizon AI Price Prediction**:
   - Multi-step sequence-to-vector forecasting (1 to 30 days ahead).
   - Generates daily predicted High, Low, and Close prices with calculated Expected Return percentage.
   - Transparent backtesting visualizer displaying historical actuals against model predictions.

2. **Derivatives & Quantitative Signals**:
   - Real-time **Put-Call Ratio (PCR)** calculation from live option chains.
   - **Implied Volatility (IV)** extraction (At-The-Money Call/Put IV and Volatility Skew).
   - **Futures Premium / Discount** calculations mapped across supported NSE equities.

3. **Multi-Layer NLP Sentiment Engine**:
   - Real-time financial headline extraction via GNews API.
   - **FinBERT** (`distilbert-base-financial`) relation extraction and sentiment classification.
   - **VADER Sentiment Analysis** (`nltk.sentiment.vader`) for compound market sentiment scoring.
   - **Corporate Ecosystem Knowledge Base**: Maps parent-subsidiary structures and strategic partnerships (e.g., Tata Sons, Reliance, BlackRock, Microsoft).

4. **Interactive Financial Dashboard**:
   - Real-time sector performance tracker across 10 major NSE sectors (IT, Banking, FMCG, Pharma, Energy, Metals, etc.).
   - Interactive Recharts visualization with customizable timeframes (1W, 1M, 3M, 1Y, ALL).
   - Dynamic watchlists with animated sparklines and live pricing data.
   - Portfolio allocation and valuation overview.

5. **Modern, Polished UI/UX**:
   - Dark theme interface styled with Tailwind CSS and Radix UI primitives.
   - Smooth page transitions and micro-interactions powered by Framer Motion.

---

## 🔬 Prediction Methodology

The prediction pipeline operates across four coordinated stages:

### 1. Data Normalization & Sequence Formation
To prevent non-stationarity issues associated with raw price data, historical closing prices are transformed into daily percentage returns:
$$\text{Return}_t = \frac{\text{Price}_t - \text{Price}_{t-1}}{\text{Price}_{t-1}}$$
The normalized returns are scaled into $[0, 1]$ using `MinMaxScaler` and grouped into sliding sequence windows ($T = 60$ days).

### 2. Multi-Step LSTM Neural Network
The neural network topology consists of:
* **Layer 1**: `LSTM(units=64, return_sequences=True)` + `Dropout(0.2)`
* **Layer 2**: `LSTM(units=32, return_sequences=False)` + `Dropout(0.2)`
* **Layer 3**: `Dense(units=16, activation='relu')`
* **Output Layer**: `Dense(units=future_days)` (predicts all target horizon days simultaneously)
* **Optimization**: Adam optimizer minimizing Mean Squared Error (MSE) loss.

### 3. Factor Signal Aggregation
* **Composite Sentiment Score** ($S \in [-1, 1]$):
  $$S = 0.7 \cdot \text{VADER}_{\text{compound}} + 0.3 \cdot \text{FinBERT}_{\text{score}}$$
* **Composite Derivatives Score** ($D \in [-1, 1]$):
  $$D = 0.6 \cdot \text{Futures}_{\text{premium\_score}} + 0.4 \cdot \text{PCR}_{\text{score}}$$

### 4. Decaying Influence Boosting
The base LSTM percentage-change predictions are adjusted using a time-decaying influence function:
$$\text{Boost}_d = (S \cdot \alpha_{\text{sentiment}} + D \cdot \alpha_{\text{derivatives}}) \times \left(1 - \frac{d}{N}\right) \times \gamma^d$$
Where $\alpha_{\text{sentiment}} = 0.03$, $\alpha_{\text{derivatives}} = 0.02$, $\gamma = 0.85$ (daily decay factor), and $N$ is total predicted days.

---

## 💻 Tech Stack

### Frontend
- **Framework**: Next.js 15 (App Router, React 19)
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS 3.4, PostCSS, Autoprefixer
- **UI Components**: Shadcn UI / Radix UI, Lucide Icons
- **Charts & Graphs**: Recharts, Embla Carousel
- **Animations**: Framer Motion, Tailwind Animate

### Backend
- **Framework**: Flask 3.1, Werkzeug
- **Language**: Python 3.9+
- **Machine Learning**: TensorFlow 2.x (Keras), Scikit-Learn
- **NLP / Sentiment**: Hugging Face Transformers (FinBERT), NLTK VADER, GNews
- **Market Data APIs**: Upstox Python SDK, yfinance
- **Database**: SQLite with Flask-SQLAlchemy ORM
- **CORS**: Flask-CORS

---

## 📁 Project Structure

```text
trivestiq_app/
|-- src/                              # Unified backend modules
|   |-- database/                     # SQLite database files
|   |-- models/                       # SQLAlchemy user/auth models
|   |-- routes/                       # Modular Flask blueprints
|   |-- prediction_service.py         # LSTM, Derivatives, and NLP engines
|   +-- main.py                       # Flask application entry point
|
|-- trivestiq_prediction_api/         # Dedicated Prediction Backend
|   |-- src/
|   |   |-- routes/                   # Route handlers (prediction, news, watchlist, sector)
|   |   |-- models/                   # User schemas
|   |   |-- prediction_service.py     # Multi-step LSTM & NLP pipeline
|   |   |-- upstox_service.py         # Upstox API client integration
|   |   +-- main.py                   # API runner with CORS configuration
|   |-- generate_token.py             # Upstox OAuth token generator
|   |-- requirements.txt              # Backend dependencies
|   +-- .env.example                  # Environment configuration template
|
|-- trivestiq_dashboard/
|   +-- trivestiq_original/           # Next.js 15 Frontend Application
|       |-- src/
|       |   |-- app/                  # App Router pages (prediction, sector, watchlist, news)
|       |   |-- components/           # Reusable UI & Chart components
|       |   |-- hooks/                # Custom React hooks (toast, mobile detection)
|       |   +-- lib/                  # Utility helper functions
|       |-- package.json              # Frontend dependencies and scripts
|       |-- tailwind.config.js        # Tailwind CSS theme configuration
|       +-- tsconfig.json             # TypeScript configuration
|
|-- authenticate_upstox.py            # Upstox OAuth authentication helper
|-- INTEGRATION_GUIDE.md              # End-to-end integration walkthrough
|-- test_api.py                       # Automated API test suite
|-- requirements.txt                  # Root Python requirements
|-- .gitignore                        # Git exclusion rules
+-- README.md                         # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

Ensure the following runtimes are installed on your machine:
- **Node.js**: v20.x or higher (with npm or pnpm)
- **Python**: v3.9 to v3.12
- **Git**

---

### 1. Backend Setup (Flask API)

1. Open a terminal and navigate to the backend directory:
   ```bash
   cd trivestiq_prediction_api
   ```

2. Create and activate a Python virtual environment:
   ```bash
   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials (Upstox API keys, GNews key, etc.)
   ```

5. Start the backend API server:
   ```bash
   python src/main.py
   ```
   The API will start at `http://localhost:5000`.

---

### 2. Frontend Setup (Next.js Dashboard)

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd trivestiq_dashboard/trivestiq_original
   ```

2. Install Node.js dependencies:
   ```bash
   npm install --legacy-peer-deps
   ```

3. Start the Next.js development server:
   ```bash
   npm run dev
   ```

4. Open your browser and navigate to:
   ```text
   http://localhost:3000
   ```

---

## 📡 API Reference

| Method | Endpoint | Description | Payload Example |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/prediction/predict` | Generate multi-day stock price predictions | `{"stock_symbol": "RELIANCE.NS", "days": 10}` |
| `GET` | `/api/prediction/symbols` | List all supported stock tickers | *None* |
| `GET` | `/api/prediction/health` | Health check for prediction microservice | *None* |
| `GET` | `/api/dashboard` | Fetch watchlist highlights and portfolio stats | *None* |
| `GET` | `/api/sector-growth` | Fetch performance across major NSE sectors | *None* |
| `GET` | `/api/news` | Retrieve top financial news headlines | *None* |
| `POST` | `/api/watchlist` | Retrieve customized watchlist ticker data | `{"symbols": ["TCS.NS", "INFY.NS"]}` |

---

## ⚙️ Environment Configuration

Create a `.env` file in `trivestiq_prediction_api/` based on `.env.example`:

```env
# Upstox API Credentials
UPSTOX_API_KEY1=your_upstox_api_key_here
UPSTOX_API_SECRET1=your_upstox_api_secret_here
UPSTOX_REDIRECT_URI1=http://127.0.0.1:5000/api/upstox/callback

# GNews API
GNEWS_API_KEY=your_gnews_api_key_here

# Server Configuration
FLASK_RUN_HOST=0.0.0.0
FLASK_RUN_PORT=5000
SECRET_KEY=your_secret_key_here
```

---

## 📈 Supported Equities & Indices

TriVestIQ provides out-of-the-box support and derivatives mapping for top NSE equities and benchmark indices:

- **RELIANCE.NS** (Reliance Industries)
- **TCS.NS** (Tata Consultancy Services)
- **HDFCBANK.NS** (HDFC Bank)
- **INFY.NS** (Infosys)
- **ICICIBANK.NS** (ICICI Bank)
- **TATAMOTORS.NS** (Tata Motors)
- **BAJAJFINSV.NS** (Bajaj Finserv)
- **JIOFIN.NS** (Jio Financial Services)
- **NIFTY.NS** (NIFTY 50 Benchmark Index)
- **BANKNIFTY.NS** (NIFTY Bank Index)

---

## ⚠️ Disclaimer

TriVestIQ and its generated predictions are intended **for educational and research purposes only**. Financial markets are subject to high volatility and risk. Predictions generated by machine learning models should not be considered formal financial advice or investment recommendations. Always perform independent due diligence or consult a certified financial advisor.

---

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE) for more details.
