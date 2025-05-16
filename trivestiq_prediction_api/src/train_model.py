# --- src/train_model.py (Standalone Model Training Pipeline) ---
import os
import sys
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

# Ensure project root is in import path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.prediction_service import get_supported_symbols, fetch_upstox_data, find_instrument_key

def build_lstm_architecture(time_steps, future_days):
    """Constructs the stacked LSTM neural network"""
    model = Sequential([
        LSTM(64, return_sequences=True, input_shape=(time_steps, 1)),
        Dropout(0.2),
        LSTM(32, return_sequences=False),
        Dropout(0.2),
        Dense(16, activation='relu'),
        Dense(future_days)
    ])
    model.compile(optimizer='adam', loss='mean_squared_error')
    return model

def prep_sequences(data, time_steps, future_days):
    """Converts returns array into sliding input-output windows"""
    X, y = [], []
    for i in range(len(data) - time_steps - future_days + 1):
        X.append(data[i:(i + time_steps), 0])
        y.append(data[i + time_steps: i + time_steps + future_days, 0])
    return np.array(X), np.array(y)

def run_training_pipeline(symbol, epochs=15, batch_size=32):
    print(f"\n=== Starting Standalone Training for {symbol} ===")
    
    # 1. Resolve instrument key
    key, display_name = find_instrument_key(symbol)
    if not key:
        print(f"Error: Could not resolve key for {symbol}. Falling back to default yfinance data...")
        # Since Upstox credentials are sandbox, we default to yfinance offline simulation training
        import yfinance as yf
        df = yf.download(symbol, period="5y", interval="1d")
    else:
        # Fetch data via Upstox API
        from datetime import datetime, timedelta
        to_date = datetime.now().strftime("%Y-%m-%d")
        from_date = (datetime.now() - timedelta(days=5*365)).strftime("%Y-%m-%d")
        df = fetch_upstox_data(key, "day", from_date, to_date)
        if df is None or df.empty:
            import yfinance as yf
            df = yf.download(symbol, period="5y", interval="1d")

    if df.empty:
        print("Error: No data available for training.")
        return False

    # 2. Extract close prices & calculate returns
    close_prices = df['Close'].values.reshape(-1, 1)
    returns = np.diff(close_prices, axis=0) / close_prices[:-1]
    
    # 3. Scale returns
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_returns = scaler.fit_transform(returns)
    
    # 4. Generate sequences
    time_steps = 60
    future_days = 10
    X, y = prep_sequences(scaled_returns, time_steps, future_days)
    
    if len(X) == 0:
        print("Error: Insufficient history size for the configured sliding lookback window.")
        return False
        
    X = X.reshape(X.shape[0], X.shape[1], 1)
    
    # Train-test split
    split = int(len(X) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    
    print(f"Dataset Size: {len(X)} samples")
    print(f"Training set: {len(X_train)} samples | Validation set: {len(X_test)} samples")
    
    # 5. Build and Train
    model = build_lstm_architecture(time_steps, future_days)
    model.summary()
    
    print("\nTraining LSTM network...")
    history = model.fit(
        X_train, y_train,
        epochs=epochs,
        batch_size=batch_size,
        validation_data=(X_test, y_test),
        verbose=1
    )
    
    # 6. Save model weights
    model_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, f"{symbol.split('.')[0]}_lstm.h5")
    model.save(model_path)
    print(f"\nModel weights saved successfully to: {model_path}")
    return True

if __name__ == '__main__':
    # Train first constituent (RELIANCE.NS) as validation run
    run_training_pipeline("RELIANCE.NS", epochs=5)
