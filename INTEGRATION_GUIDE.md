# Trivestiq Dashboard with Integrated Prediction Logic

This document provides instructions for running the integrated Trivestiq dashboard with stock price prediction functionality.

## Overview

The integration consists of two main components:
1. **Frontend**: Next.js React application (Trivestiq Dashboard)
2. **Backend**: Flask API service for stock price predictions

## Architecture

- **Frontend**: Located in `/home/ubuntu/trivestiq_dashboard/trivestiq_original/`
- **Backend**: Located in `/home/ubuntu/trivestiq_prediction_api/`
- **Communication**: Frontend calls backend API at `http://localhost:5000/api/prediction/predict`

## Prerequisites

- Node.js (v20.18.0 or higher)
- Python 3.11
- npm or yarn package manager

## Setup Instructions

### 1. Backend Setup (Flask API)

```bash
# Navigate to the backend directory
cd /home/ubuntu/trivestiq_prediction_api

# Activate the virtual environment
source venv/bin/activate

# Install dependencies (if not already installed)
pip install -r requirements.txt

# Start the Flask server
python src/main.py
```

The backend will start on `http://localhost:5000`

### 2. Frontend Setup (Next.js Dashboard)

```bash
# Navigate to the frontend directory
cd /home/ubuntu/trivestiq_dashboard/trivestiq_original

# Install dependencies (if not already installed)
npm install --legacy-peer-deps

# Start the development server
npm run dev
```

The frontend will start on `http://localhost:3000`

## Usage

1. Open your web browser and navigate to `http://localhost:3000`
2. Click on the "Prediction" tab in the navigation menu
3. Enter a stock symbol (e.g., `RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`)
4. Click the "Predict" button
5. View the generated predictions including:
   - Price prediction chart for the next 10 days
   - Detailed daily predictions table with high, low, close prices
   - Summary statistics (predicted high, low, expected return)

## API Endpoints

The backend provides the following endpoints:

- `POST /api/prediction/predict` - Generate stock price predictions
- `GET /api/prediction/symbols` - Get list of supported stock symbols
- `GET /api/prediction/health` - Health check endpoint

### Example API Request

```bash
curl -X POST http://localhost:5000/api/prediction/predict \
  -H "Content-Type: application/json" \
  -d '{"stock_symbol": "RELIANCE.NS", "days": 10}'
```

## Features

### Prediction Logic
- Simplified stock prediction service that simulates LSTM-based predictions
- Generates realistic price movements with trend and volatility
- Supports 10+ popular Indian stock symbols
- Provides high, low, and closing price predictions

### Frontend Integration
- Real-time API calls to the Flask backend
- Interactive charts using Recharts library
- Responsive design with dark theme
- Error handling and loading states
- Detailed prediction tables and summary statistics

## Supported Stock Symbols

The system supports the following stock symbols:
- RELIANCE.NS (Reliance Industries)
- TCS.NS (Tata Consultancy Services)
- HDFCBANK.NS (HDFC Bank)
- INFY.NS (Infosys)
- ICICIBANK.NS (ICICI Bank)
- HINDUNILVR.NS (Hindustan Unilever)
- ITC.NS (ITC Limited)
- SBIN.NS (State Bank of India)
- BHARTIARTL.NS (Bharti Airtel)
- KOTAKBANK.NS (Kotak Mahindra Bank)

## Technical Details

### Backend Components
- `src/main.py` - Flask application entry point
- `src/prediction_service.py` - Stock prediction logic
- `src/routes/prediction.py` - API route handlers
- Flask-CORS enabled for cross-origin requests

### Frontend Components
- `src/app/prediction/page.tsx` - Main prediction page component
- Integrated with existing Trivestiq dashboard design
- Uses TypeScript for type safety
- Responsive design with Tailwind CSS

## Troubleshooting

### Common Issues

1. **Backend not starting**: Ensure all Python dependencies are installed
2. **Frontend API errors**: Verify the backend is running on port 5000
3. **CORS errors**: Flask-CORS is configured to allow all origins
4. **Dependency conflicts**: Use `--legacy-peer-deps` flag for npm install

### Logs and Debugging

- Backend logs are displayed in the terminal where Flask is running
- Frontend errors can be viewed in the browser's developer console
- API responses can be tested using curl or Postman

## Production Deployment

For production deployment:

1. **Backend**: Use a production WSGI server like Gunicorn
2. **Frontend**: Build the application with `npm run build`
3. **Environment**: Configure proper environment variables
4. **Security**: Implement authentication and rate limiting
5. **Database**: Replace the simulation with real market data APIs

## Disclaimer

The prediction logic is for demonstration purposes only. The generated predictions are simulated and should not be used for actual investment decisions. Always consult with financial advisors before making investment choices.

