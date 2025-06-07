# --- src/prediction_service.py (Derivatives-Enhanced Version) ---

# --- STAGE 0: IMPORTS AND CONFIGURATION ---
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import yfinance as yf
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime, timedelta, date
import pytz
import random
import json
import requests
from gnews import GNews
from transformers import pipeline
from nltk.sentiment import SentimentIntensityAnalyzer
import traceback
import nltk
import math
import upstox_client
from upstox_client.rest import ApiException
import gzip
import io

# --- Download NLTK data ---
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    print("Downloading NLTK vader_lexicon...")
    nltk.download('vader_lexicon')
    print("NLTK vader_lexicon downloaded.")

# --- Configuration ---
UPSTOX_API_KEY = os.environ.get("UPSTOX_API_KEY1")
UPSTOX_API_SECRET = os.environ.get("UPSTOX_API_SECRET1")
DATA_INTERVAL = "day"
HISTORICAL_YEARS = 5
TARGET_COLUMN = "Close"
TRAIN_SPLIT_RATIO = 0.8
TIME_STEPS = 60
LSTM_UNITS_1 = 64
LSTM_UNITS_2 = 32
DENSE_UNITS = 16
EPOCHS = 30
BATCH_SIZE = 32
FUTURE_DAYS_TRAIN = 10
INSTRUMENT_MASTER_URL = "https://assets.upstox.com/market-quote/instruments/exchange/complete.csv.gz"
current_token_info = None
instrument_df = None
TOKEN_FILE = "upstox_token.json"

# --- Boosting Constants ---
MAX_SENTIMENT_BOOST = 0.03  # Max 3% price impact from sentiment
MAX_DERIVATIVES_BOOST = 0.02  # Max 2% price impact from derivatives
DECAY_FACTOR = 0.85  # Daily decay of non-technical factors

# --- Derivatives Configuration ---
DERIVATIVES_FEATURE_MAP = {
    'RELIANCE.NS': {'futures': 'RELIANCE.NS', 'options': True},
    'TCS.NS': {'futures': 'TCS.NS', 'options': True},
    'HDFCBANK.NS': {'futures': 'HDFCBANK.NS', 'options': True},
    'INFY.NS': {'futures': 'INFY.NS', 'options': True},
    'ICICIBANK.NS': {'futures': 'ICICIBANK.NS', 'options': True},
    'TATAMOTORS.NS': {'futures': 'TATAMOTORS.NS', 'options': True},
    'BAJAJFINSV.NS': {'futures': 'BAJAJFINSV.NS', 'options': True},
    'JIOFIN.NS': {'futures': 'JIOFIN.NS', 'options': True},
    'NIFTY.NS': {'futures': 'NIFTY_F1.NS', 'options': True},
    'BANKNIFTY.NS': {'futures': 'BANKNIFTY_F1.NS', 'options': True}
}

# --- KNOWLEDGE BASE 1: CORPORATE STRUCTURE MAP ---
CORPORATE_STRUCTURE_MAP = {
    'TCS.NS': {'parent': 'Tata Sons', 'siblings': ['TATAMOTORS.NS', 'TATASTEEL.NS', 'TITAN.NS']},
    'TATAMOTORS.NS': {'parent': 'Tata Sons', 'siblings': ['TCS.NS', 'TATASTEEL.NS', 'TITAN.NS']},
    'RELIANCE.NS': {'parent': 'Reliance Industries', 'siblings': ['JIOFIN.NS']},
    'INFY.NS': {'parent': 'Infosys', 'siblings': []},
    'LT.NS': {'parent': 'Larsen & Toubro', 'siblings': []},
}

# --- KNOWLEDGE BASE 2: STRATEGIC PARTNERSHIP MAP ---
PARTNERSHIP_MAP = {
    'BAJAJFINSV.NS': {'partners': ['bajaj finance', 'mobikwik', 'microsoft']},
    'JIOFIN.NS': {'partners': ['blackrock']},
    'LT.NS': {'partners': ['komatsu', 'alstom', 'mbda', 'sargent & lundy', 'titagarh wagons', 'npcil']},
    'BHEL.NS': {'partners': ['titagarh wagons', 'npcil', 'libcoin']},
    'TATAMOTORS.NS': {'partners': ['drdo', 'tata power sed', 'jaguar land rover', 'jlr']},
    'BHARTIARTL.NS': {'partners': ['google']},
    'RAILTEL.NS': {'partners': ['microsoft']},
    'HAL.NS': {'partners': ['safran', 'drdo', 'isro']},
    'RELIANCE.NS': {'partners': ['bp', 'aramco', 'pif', 'disney', 'ndtv']},
    'TATASTEEL.NS': {'partners': ['uk government']},
    'JSWSTEEL.NS': {'partners': ['jsw paints', 'akzo nobel']},
}

# --- Initialize Heavy NLP Models ---
print("Initializing NLP models... This may take a few moments.")
FINBERT_PIPELINE = pipeline("text-classification", model="yseop/distilbert-base-financial-relation-extraction")
VADER_ANALYZER = SentimentIntensityAnalyzer()
print("Models initialized successfully.")

# --- Helper Functions (Original) ---
def save_token_info(token_info):
    try:
        token_to_save = token_info.copy()
        if "expires_at" in token_to_save and isinstance(token_to_save["expires_at"], datetime):
            token_to_save["expires_at"] = token_to_save["expires_at"].isoformat()
        with open(TOKEN_FILE, "w") as f:
            json.dump(token_to_save, f, indent=4)
        print(f"Token info successfully saved to {TOKEN_FILE}")
    except Exception as e:
        print(f"Error saving token info: {e}")

def load_token_info():
    if not os.path.exists(TOKEN_FILE): return None
    try:
        with open(TOKEN_FILE, "r") as f:
            token_info = json.load(f)
            if "expires_at" in token_info and isinstance(token_info["expires_at"], str):
                token_info["expires_at"] = datetime.fromisoformat(token_info["expires_at"].replace('Z', '+00:00'))
            return token_info
    except Exception as e:
        print(f"Error loading or parsing token info: {e}")
        return None

def refresh_access_token(token_data):
    if not token_data or "refresh_token" not in token_data:
        print("CRITICAL: Refresh token not found.")
        return None
    print("Attempting to refresh access token...")
    try:
        config = upstox_client.Configuration()
        api_instance = upstox_client.LoginApi(upstox_client.ApiClient(config))
        response = api_instance.token("v2", client_id=UPSTOX_API_KEY, client_secret=UPSTOX_API_SECRET, grant_type="refresh_token", refresh_token=token_data["refresh_token"])
        new_token_info = response.to_dict()
        new_token_info["expires_at"] = datetime.now() + timedelta(seconds=new_token_info.get("expires_in", 3600))
        print("Token refreshed successfully.")
        return new_token_info
    except ApiException as e:
        print(f"CRITICAL: Upstox API error during token refresh. Body: {e.body}")
        return None

def get_valid_api_client():
    global current_token_info
    if current_token_info is None:
        current_token_info = load_token_info()

    if not current_token_info or "access_token" not in current_token_info:
        print("No access token found in token file.")
        return None
    
    try:
        configuration = upstox_client.Configuration()
        configuration.access_token = current_token_info["access_token"]
        print("API client configured with the available token.")
        return upstox_client.ApiClient(configuration)
    except Exception as e:
        print(f"Failed to configure API client with token: {e}")
        return None

def load_instrument_master():
    global instrument_df
    if instrument_df is not None: return True
    try:
        response = requests.get(INSTRUMENT_MASTER_URL)
        response.raise_for_status()
        with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as gz:
            instrument_df = pd.read_csv(gz)
        return True
    except Exception as e:
        print(f"Error loading instrument master: {e}")
        return False

def find_instrument_key(search_query):
    global instrument_df
    if instrument_df is None and not load_instrument_master(): return None, None
    search_query_upper = search_query.upper().replace(".NS", "")
    match = instrument_df[(instrument_df['tradingsymbol'] == search_query_upper) & (instrument_df['exchange'] == 'NSE_EQ')]
    if not match.empty:
        return match.iloc[0]['instrument_key'], match.iloc[0]['tradingsymbol']
    return None, None

def fetch_upstox_data(instrument_key, interval, from_date_str, to_date_str):
    api_client = get_valid_api_client()
    if not api_client: return None
    history_api = upstox_client.HistoryApi(api_client)
    try:
        api_response = history_api.get_historical_candle_data(instrument_key, interval, to_date_str, from_date_str)
        df = pd.DataFrame(api_response.data.candles, columns=["Date", "Open", "High", "Low", "Close", "Volume", "OI"])
        df["Date"] = pd.to_datetime(df["Date"])
        df.set_index("Date", inplace=True)
        return df.sort_index()
    except Exception as e:
        print(f"Error fetching Upstox data: {e}")
        return None

# --- Derivatives Functions ---
def get_derivatives_features(symbol: str, current_price: float):
    """Fetch and calculate derivatives-based features"""
    features = {}
    deriv_info = DERIVATIVES_FEATURE_MAP.get(symbol, {})
    
    # 1. Options features (if available)
    if deriv_info.get('options', False):
        try:
            ticker = yf.Ticker(symbol)
            expirations = ticker.options
            if expirations:
                nearest_expiry = expirations[0]
                chain = ticker.option_chain(nearest_expiry)
                
                # Put-Call Ratio
                put_oi = chain.puts['openInterest'].sum()
                call_oi = chain.calls['openInterest'].sum()
                features['put_call_ratio'] = put_oi / call_oi if call_oi > 0 else 0
                
                # Implied Volatility (ATM)
                atm_range = 0.02  # 2% range
                atm_calls = chain.calls[
                    (chain.calls['strike'] >= current_price * (1 - atm_range)) &
                    (chain.calls['strike'] <= current_price * (1 + atm_range))
                ]
                atm_puts = chain.puts[
                    (chain.puts['strike'] >= current_price * (1 - atm_range)) &
                    (chain.puts['strike'] <= current_price * (1 + atm_range))
                ]
                
                call_iv = atm_calls['impliedVolatility'].mean() if not atm_calls.empty else 0
                put_iv = atm_puts['impliedVolatility'].mean() if not atm_puts.empty else 0
                features['implied_volatility'] = (call_iv + put_iv) / 2
                
                # Volatility Skew
                features['volatility_skew'] = put_iv - call_iv
        except Exception as e:
            print(f"Error fetching options data for {symbol}: {e}")
    
    # 2. Futures features (if available)
    futures_symbol = deriv_info.get('futures')
    if futures_symbol:
        try:
            futures_data = yf.download(futures_symbol, period="2d", progress=False)
            if not futures_data.empty:
                futures_price = futures_data['Close'].iloc[-1]
                
                # Futures Premium
                features['futures_premium'] = (futures_price - current_price) / current_price
        except Exception as e:
            print(f"Error fetching futures data for {futures_symbol}: {e}")
    
    return features

def add_derivatives_features(df: pd.DataFrame, symbol: str):
    """Add derivatives features to the dataframe"""
    if df.empty:
        return df
    
    # Get current price
    current_price = df['Close'].iloc[-1]
    
    # Calculate derivatives features
    deriv_features = get_derivatives_features(symbol, current_price)
    
    # Add features to last row
    for feature, value in deriv_features.items():
        df.loc[df.index[-1], feature] = value
    
    # Forward fill for historical rows
    for feature in deriv_features.keys():
        if feature in df.columns:
            df[feature].fillna(method='ffill', inplace=True)
            df[feature].fillna(0, inplace=True)
        else:
            # Initialize with zeros if feature doesn't exist
            df[feature] = 0
    
    return df

# --- Boosting Functions ---
def adjust_future_prices_with_factors(base_predictions, sentiment_score, derivatives_score, days):
    """
    Adjust LSTM predictions with sentiment/derivatives factors
    using controlled, decaying influence
    """
    adjusted_predictions = []
    current_sentiment_boost = sentiment_score * MAX_SENTIMENT_BOOST
    current_derivatives_boost = derivatives_score * MAX_DERIVATIVES_BOOST
    
    for i, price in enumerate(base_predictions):
        # Calculate daily adjustment factor (decaying influence)
        daily_boost = (current_sentiment_boost + current_derivatives_boost) * (1 - i/days)
        adjusted_price = price * (1 + daily_boost)
        adjusted_predictions.append(adjusted_price)
        
        # Apply decay for next day
        current_sentiment_boost *= DECAY_FACTOR
        current_derivatives_boost *= DECAY_FACTOR
    
    return np.array(adjusted_predictions).reshape(-1, 1)

# --- ML Functions ---
def create_sequences(data, time_steps, future_days=FUTURE_DAYS_TRAIN):
    X, y = [], []
    for i in range(len(data) - time_steps - future_days + 1):
        X.append(data[i:(i + time_steps), 0])
        y.append(data[i + time_steps: i + time_steps + future_days, 0])
    return np.array(X), np.array(y)

def train_and_predict_lstm(df, target_column, time_steps, epochs, batch_size, future_days):
    pct_change = df[target_column].pct_change().fillna(0)
    last_actual_price = df[target_column].iloc[-1]
    
    data = pct_change.values.reshape(-1, 1)
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data)

    X, y = create_sequences(scaled_data, time_steps, future_days)
    if len(X) == 0:
        raise ValueError("Not enough data for training.")
    X = X.reshape(X.shape[0], X.shape[1], 1)

    train_size = int(len(X) * TRAIN_SPLIT_RATIO)
    X_train, X_test = X[:train_size], X[train_size:]
    y_train, y_test_scaled = y[:train_size], y[train_size:]

    model = Sequential([
        LSTM(LSTM_UNITS_1, return_sequences=True, input_shape=(time_steps, 1)),
        Dropout(0.2),
        LSTM(LSTM_UNITS_2, return_sequences=False),
        Dropout(0.2),
        Dense(DENSE_UNITS, activation='relu'),
        Dense(future_days)
    ])
    model.compile(optimizer='adam', loss='mean_squared_error')
    
    print(f"Training Multi-Step LSTM model for {epochs} epochs...")
    model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size, verbose=1)

    # Generate predictions for meta-model signal
    full_preds_scaled = model.predict(X, verbose=0)
    signal_pct_changes = scaler.inverse_transform(full_preds_scaled[:, 0].reshape(-1, 1)).flatten()
    signal_series = pd.Series(signal_pct_changes, index=df.index[time_steps:time_steps+len(signal_pct_changes)])
    
    # Test predictions
    test_predictions_scaled = model.predict(X_test)
    predicted_pct_changes = scaler.inverse_transform(test_predictions_scaled)
    test_predictions_unscaled_prices = []
    test_actual_prices = df[target_column].iloc[train_size + time_steps:].values
    for i in range(len(predicted_pct_changes)):
        previous_day_price = test_actual_prices[i-1] if i > 0 else df[target_column].iloc[train_size + time_steps - 1]
        predicted_price = previous_day_price * (1 + predicted_pct_changes[i][0])
        test_predictions_unscaled_prices.append(predicted_price)

    # Future prediction
    last_sequence = scaled_data[-time_steps:].reshape(1, time_steps, 1)
    future_predictions_scaled = model.predict(last_sequence, verbose=0)[0]
    future_pct_changes = scaler.inverse_transform(future_predictions_scaled.reshape(-1, 1)).flatten()

    future_predictions_unscaled = []
    current_price = last_actual_price
    for pct in future_pct_changes:
        predicted_price = current_price * (1 + pct)
        future_predictions_unscaled.append(predicted_price)
        current_price = predicted_price
    
    # Calculate composite sentiment score (range: -1 to 1)
    sentiment_score = 0
    if 'target_vader_mean' in df.columns:
        sentiment_score += min(max(df['target_vader_mean'].iloc[-1], -1), 1) * 0.7
    if 'partnership_finbert_sum' in df.columns:
        sentiment_score += min(df['partnership_finbert_sum'].iloc[-1]/5, 1) * 0.3
    
    # Calculate composite derivatives score (range: -1 to 1)
    derivatives_score = 0
    if 'futures_premium' in df.columns:
        derivatives_score += min(max(df['futures_premium'].iloc[-1] * 20, -1), 1) * 0.6
    if 'put_call_ratio' in df.columns:
        pcr = df['put_call_ratio'].iloc[-1]
        normalized_pcr = min(max(pcr, 0.5), 1.5)  # Clamp to 0.5-1.5 range
        pcr_score = (1.0 - normalized_pcr) * 2  # Convert to -1 to 1 range
        derivatives_score += min(max(pcr_score, -1), 1) * 0.4
    
    # Adjust future predictions with sentiment/derivatives factors
    base_future_predictions = np.array(future_predictions_unscaled).reshape(-1, 1)
    adjusted_future_predictions = adjust_future_prices_with_factors(
        base_future_predictions.flatten(),
        sentiment_score,
        derivatives_score,
        future_days
    )
    
    return {
        "train_size": train_size,
        "time_steps": time_steps,
        "test_predictions": np.array(test_predictions_unscaled_prices).reshape(-1, 1),
        "future_predictions": adjusted_future_predictions,
        "lstm_signal": signal_series,
        "sentiment_score": sentiment_score,
        "derivatives_score": derivatives_score
    }

# --- Sentiment Engine Functions ---
def fetch_indian_news_data(query: str, period: str):
    try:
        google_news = GNews(language='en', country='IN', period=period, max_results=30)
        news_list = google_news.get_news(f'"{query}"')
        if not news_list: return pd.DataFrame()
        news_df = pd.DataFrame(news_list)
        date_col = 'published date' if 'published date' in news_df.columns else 'published_at' if 'published_at' in news_df.columns else None
        
        if date_col:
            news_df.rename(columns={date_col: 'published_at'}, inplace=True)
            news_df['published_at'] = pd.to_datetime(news_df['published_at'], errors='coerce', utc=True)
            news_df.dropna(subset=['published_at'], inplace=True)
        else:
            return pd.DataFrame()

        return news_df[['title', 'published_at', 'description']]
    except Exception as e:
        print(f"Error fetching news for '{query}': {e}")
        return pd.DataFrame()

def calculate_sentiment_metrics(text: str) -> dict:
    try:
        finbert_result = FINBERT_PIPELINE(text, truncation=True)[0]
        label_map = {'relation': 0.8, 'no_relation': 0.1, 'other': 0.0}
        finbert_score = label_map.get(finbert_result['label'], 0.0) * finbert_result['score']
    except Exception as e:
        print(f"FinBERT sentiment calculation failed: {e}. Defaulting to 0.")
        finbert_score = 0.0

    try:
        vader_score = VADER_ANALYZER.polarity_scores(text)['compound']
    except Exception as e:
        print(f"VADER sentiment calculation failed: {e}. Defaulting to 0.")
        vader_score = 0.0
    
    return {'finbert_score': finbert_score, 'vader_compound': vader_score}

def generate_ecosystem_news_features(target_ticker: str, news_period: str) -> pd.DataFrame:
    print(f"\n--- [Sentiment Engine] Analyzing news for {target_ticker}'s ecosystem ---")
    entities_to_search = {target_ticker.split('.')[0]}
    
    if target_ticker in CORPORATE_STRUCTURE_MAP:
        entities_to_search.add(CORPORATE_STRUCTURE_MAP[target_ticker]['parent'])
        entities_to_search.update(s.split('.')[0] for s in CORPORATE_STRUCTURE_MAP[target_ticker]['siblings'])
    
    target_partners = PARTNERSHIP_MAP.get(target_ticker, {}).get('partners', [])
    
    all_features = []
    for entity in entities_to_search:
        news_df = fetch_indian_news_data(entity, period=news_period)
        for partner in target_partners:
            news_df = pd.concat([news_df, fetch_indian_news_data(f'"{entity}" AND "{partner}"', period=news_period)], ignore_index=True)
        
        news_df.drop_duplicates(subset=['title'], inplace=True)
        
        for _, row in news_df.iterrows():
            full_text = row['title'] + ". " + str(row.get('description', ''))
            sentiment = calculate_sentiment_metrics(full_text)
            mentioned_partners = [p for p in target_partners if p.lower() in full_text.lower()]

            all_features.append({
                'timestamp': row['published_at'],
                'is_target_news': 1 if entity == target_ticker.split('.')[0] else 0,
                'is_partnership_news': 1 if mentioned_partners else 0,
                'finbert_score': sentiment['finbert_score'],
                'vader_compound': sentiment['vader_compound']
            })
            
    df_features = pd.DataFrame(all_features)
    if not df_features.empty:
        df_features.sort_values(by='timestamp', inplace=True)
        df_features['timestamp'] = pd.to_datetime(df_features['timestamp']).dt.tz_convert('Asia/Kolkata')
    return df_features

def prepare_daily_sentiment_features(news_df: pd.DataFrame, stock_df_original: pd.DataFrame) -> pd.DataFrame:
    stock_df = stock_df_original.copy()
    
    if not isinstance(stock_df.index, pd.DatetimeIndex):
        stock_df.index = pd.to_datetime(stock_df.index, errors='coerce')
        stock_df.dropna(subset=[stock_df.index.name if stock_df.index.name else stock_df.index.name], inplace=True)

    if stock_df.index.tz is None:
        stock_df.index = stock_df.index.tz_localize('UTC').tz_convert('Asia/Kolkata')
    else:
        stock_df.index = stock_df.index.tz_convert('Asia/Kolkata')

    stock_df['merge_date'] = stock_df.index.date 

    if news_df.empty:
        stock_df['target_vader_mean'] = 0
        stock_df['related_vader_mean'] = 0
        stock_df['partnership_finbert_sum'] = 0
        stock_df.drop(columns=['merge_date'], inplace=True)
        return stock_df

    news_df['merge_date'] = news_df['timestamp'].dt.date
    
    daily_agg = news_df.groupby('merge_date').agg(
        target_vader_mean=('vader_compound', lambda x: x[news_df.loc[x.index, 'is_target_news'] == 1].mean()),
        related_vader_mean=('vader_compound', lambda x: x[news_df.loc[x.index, 'is_target_news'] == 0].mean()),
        partnership_finbert_sum=('finbert_score', lambda x: x[news_df.loc[x.index, 'is_partnership_news'] == 1].sum())
    ).reset_index()
    daily_agg.rename(columns={'merge_date': 'date'}, inplace=True)
    daily_agg['date'] = pd.to_datetime(daily_agg['date']).dt.date
    
    merged_df = pd.merge(stock_df, daily_agg, left_on='merge_date', right_on='date', how='left')
    
    feature_cols = ['target_vader_mean', 'related_vader_mean', 'partnership_finbert_sum']
    merged_df[feature_cols] = merged_df[feature_cols].fillna(0)

    merged_df.set_index(stock_df.index, inplace=True)
    merged_df.drop(columns=['merge_date', 'date'], inplace=True) 
    
    return merged_df

# --- Meta-Model Functions ---
def train_and_predict_metamodel(df: pd.DataFrame, future_days: int):
    print("--- [Meta-Model] Training Random Forest on combined features ---")
    
    # Ensure target column exists
    if 'Close' not in df.columns:
        df['Close'] = df['close']  # Fallback for yfinance data
    
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df.dropna(subset=['Close'], inplace=True)

    # Calculate RSI
    delta = df['Close'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    df['RSI'] = 100 - (100 / (1 + rs))

    # Define target variable
    df['target'] = (df['Close'].shift(-future_days) > df['Close']).astype(int)
    df.dropna(inplace=True)

    # Define feature columns with derivatives
    base_features = [
        'lstm_signal', 'target_vader_mean', 'related_vader_mean',
        'partnership_finbert_sum', 'RSI', 'Volume'
    ]
    
    derivatives_features = [
        'put_call_ratio', 'implied_volatility', 'volatility_skew', 
        'futures_premium'
    ]
    
    feature_columns = base_features + derivatives_features
    
    # Ensure all features exist
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0  # Fill missing with zeros

    X, y = df[feature_columns], df['target']
    
    if len(X) < 50: 
        raise ValueError(f"Not enough data ({len(X)} rows) to train meta-model.")

    # Train Random Forest
    model = RandomForestClassifier(n_estimators=100, max_depth=7, min_samples_leaf=5, random_state=42, class_weight='balanced')
    model.fit(X, y)
    
    last_data_point = X.iloc[-1:].copy()
    prediction_proba = model.predict_proba(last_data_point)[0]
    importances = pd.Series(model.feature_importances_, index=feature_columns).sort_values(ascending=False)
    
    return prediction_proba, importances

# --- Main Service Functions ---
def predict_stock_prices(stock_symbol, days):
    try:
        instrument_key, display_name = find_instrument_key(stock_symbol)
        if not instrument_key:
            return {"success": False, "error": f"Could not find instrument for symbol: {stock_symbol}"}
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=HISTORICAL_YEARS * 365)
        df = fetch_upstox_data(instrument_key, DATA_INTERVAL, from_date.strftime("%Y-%m-%d"), to_date.strftime("%Y-%m-%d"))
        
        # Fallback to yfinance if Upstox fails
        if df is None or df.empty:
            print(f"Upstox failed, falling back to yfinance for {stock_symbol}")
            df = yf.download(stock_symbol, start=from_date, end=to_date, interval="1d")
            if df.empty:
                return {"success": False, "error": f"Could not fetch data for {stock_symbol}"}
            # Rename columns to match Upstox format
            df = df.rename(columns={
                'Open': 'Open',
                'High': 'High',
                'Low': 'Low',
                'Close': 'Close',
                'Volume': 'Volume'
            })
        
        # Add derivatives features
        df = add_derivatives_features(df, stock_symbol)
        
        # Generate sentiment features
        news_df = generate_ecosystem_news_features(stock_symbol, news_period='3m')
        model_input_df = prepare_daily_sentiment_features(news_df, df)
        
        # Train LSTM and get predictions
        prediction_results = train_and_predict_lstm(model_input_df, TARGET_COLUMN, TIME_STEPS, EPOCHS, BATCH_SIZE, days)
        
        # Add LSTM signal to dataframe
        model_input_df['lstm_signal'] = np.nan
        if not prediction_results["lstm_signal"].empty:
            model_input_df.loc[prediction_results["lstm_signal"].index, 'lstm_signal'] = prediction_results["lstm_signal"]
        model_input_df['lstm_signal'] = model_input_df['lstm_signal'].fillna(method='ffill').fillna(0)
        
        # Add derivatives again to ensure they're in the final DF
        model_input_df = add_derivatives_features(model_input_df, stock_symbol)
        
        # Train meta-model
        prediction_proba, feature_importances = train_and_predict_metamodel(model_input_df, days)

        # Generate recommendation
        confidence_up = prediction_proba[1]
        if confidence_up > 0.65:
            verdict = "Strong Buy"
        elif confidence_up > 0.55:
            verdict = "Buy"
        elif confidence_up < 0.35:
            verdict = "Strong Sell"
        elif confidence_up < 0.45:
            verdict = "Sell"
        else:
            verdict = "Neutral"
        
        # Add boost factors to output
        sentiment_boost = prediction_results.get("sentiment_score", 0) * MAX_SENTIMENT_BOOST
        derivatives_boost = prediction_results.get("derivatives_score", 0) * MAX_DERIVATIVES_BOOST
        
        # Package results
        recharts_data, detailed_predictions, summary_data = package_frontend_data(model_input_df, prediction_results, days)
        
        # Prepare key drivers explanation
        key_drivers = []
        for feature, importance in feature_importances.items():
            if importance > 0.05:  # Only show significant drivers
                key_drivers.append({
                    "feature": feature,
                    "importance": round(importance, 3),
                    "interpretation": interpret_feature(feature, model_input_df[feature].iloc[-1])
                })
        
        return {
            "success": True,
            "stock_symbol": display_name or stock_symbol,
            "current_price": round(model_input_df[TARGET_COLUMN].iloc[-1], 2),
            "prediction_data": recharts_data,
            "predicted_values": detailed_predictions,
            "summary": summary_data,
            "sentiment_recommendation": {
                "verdict": verdict,
                "confidence_up": f"{confidence_up:.1%}",
                "confidence_down": f"{prediction_proba[0]:.1%}",
                "key_drivers": key_drivers,
                "price_adjustment_factors": {
                    "sentiment_impact": f"{sentiment_boost:.2%}",
                    "derivatives_impact": f"{derivatives_boost:.2%}",
                    "max_possible_impact": f"{MAX_SENTIMENT_BOOST + MAX_DERIVATIVES_BOOST:.2%}"
                }
            }
        }
    except Exception as e:
        traceback.print_exc()
        return {"success": False, "error": f"An unexpected error occurred: {str(e)}"}

def interpret_feature(feature_name, current_value):
    """Provide interpretation for key features"""
    interpretations = {
        'lstm_signal': "Technical momentum indicator from LSTM",
        'target_vader_mean': "Sentiment about the target company",
        'related_vader_mean': "Sentiment about related companies",
        'partnership_finbert_sum': "Positive news about strategic partnerships",
        'RSI': "Technical overbought/oversold indicator",
        'Volume': "Trading volume activity",
        'put_call_ratio': "Options market sentiment (PCR >1 = bearish)",
        'implied_volatility': "Expected future volatility (higher=more uncertainty)",
        'volatility_skew': "Sentiment skew (positive=more put buying)",
        'futures_premium': "Futures market positioning"
    }
    
    base = interpretations.get(feature_name, "Market indicator")
    
    # Add dynamic interpretation for some features
    if feature_name == 'put_call_ratio':
        if current_value > 1.3:
            return f"{base} - Extremely bearish sentiment (Contrarian signal)"
        elif current_value < 0.7:
            return f"{base} - Extremely bullish sentiment (Contrarian signal)"
        elif current_value > 1.0:
            return f"{base} - Bearish sentiment"
        else:
            return f"{base} - Bullish sentiment"
            
    elif feature_name == 'implied_volatility':
        if current_value > 0.3:
            return f"{base} - High volatility expected (Possible event risk)"
        elif current_value < 0.15:
            return f"{base} - Low volatility expected (Stable conditions)"
        else:
            return f"{base} - Moderate volatility expected"
            
    elif feature_name == 'RSI':
        if current_value > 70:
            return f"{base} - Overbought conditions"
        elif current_value < 30:
            return f"{base} - Oversold conditions"
        else:
            return f"{base} - Neutral conditions"
    
    return base

# --- Data Packaging Function ---
# --- MODIFIED package_frontend_data FUNCTION ---
def package_frontend_data(df, prediction_results, days):
    recharts_data = []
    test_predictions = prediction_results["test_predictions"]
    test_start_index_in_df = prediction_results["train_size"] + prediction_results["time_steps"]
    test_end_index_in_df = test_start_index_in_df + len(test_predictions)

    # Historical data
    historical_part = df.iloc[:test_start_index_in_df]
    for date, row in historical_part.iterrows():
        recharts_data.append({"date": date.isoformat(), "actual": round(row[TARGET_COLUMN], 2), "predicted": None})

    # Test data - SAFE ACCESS WITH BOUNDS CHECK
    test_actuals_df = df.iloc[test_start_index_in_df:]
    num_test_points = min(len(test_predictions), len(test_actuals_df))
    
    for i in range(num_test_points):
        recharts_data.append({
            "date": test_actuals_df.index[i].isoformat(),
            "actual": round(test_actuals_df[TARGET_COLUMN].iloc[i], 2),
            "predicted": round(float(test_predictions[i][0]), 2)
        })
    
    # Calculate actual end of test data
    actual_test_end_index = test_start_index_in_df + num_test_points
    
    # Gap data - SAFE ACCESS
    if actual_test_end_index < len(df):
        gap_part = df.iloc[actual_test_end_index:]
        for date, row in gap_part.iterrows():
            recharts_data.append({"date": date.isoformat(), "actual": round(row[TARGET_COLUMN], 2), "predicted": None})

    # Future data
    last_actual_date = df.index[-1]
    future_dates = []
    current_date = last_actual_date
    while len(future_dates) < days:
        current_date += timedelta(days=1)
        if current_date.weekday() < 5:  # Monday to Friday
            future_dates.append(current_date)

    future_prices_to_show = prediction_results["future_predictions"].flatten()[:days]
    for date, price in zip(future_dates, future_prices_to_show):
        recharts_data.append({"date": date.isoformat(), "actual": None, "predicted": round(float(price), 2)})

    # Table and Summary data
    detailed_predictions = []
    for date, price in zip(future_dates, future_prices_to_show):
        detailed_predictions.append({
            "date": date.isoformat(), 
            "close": round(float(price), 2), 
            "high": round(float(price) * 1.015, 2), 
            "low": round(float(price) * 0.985, 2)
        })
    
    current_price = df[TARGET_COLUMN].iloc[-1]
    predicted_prices = [p[0] for p in prediction_results["future_predictions"]]
    summary_data = {
        "predicted_high": round(float(np.max(predicted_prices)), 2),
        "predicted_low": round(float(np.min(predicted_prices)), 2),
        "expected_return_percent": round(((predicted_prices[-1] / current_price) - 1) * 100, 2)
    }
    
    return recharts_data, detailed_predictions, summary_data

# --- API Functions ---
def get_supported_symbols():
    return list(DERIVATIVES_FEATURE_MAP.keys())

def generate_sparkline_data():
    points = []
    base = 100
    for _ in range(15):
        base += random.uniform(-2.5, 2.6)
        points.append({'price': max(base, 80)})
    return points

def get_dashboard_data():
    try:
        watchlist_symbols = get_supported_symbols()[:6]  # First 6 supported symbols
        data = yf.Tickers(watchlist_symbols)
        watchlist_highlights = []
        for symbol in watchlist_symbols:
            ticker = data.tickers[symbol]
            info = ticker.info
            price = info.get('regularMarketPrice')
            prev_close = info.get('previousClose')
            
            if price and prev_close:
                change = price - prev_close
                change_percent = (price / prev_close - 1) * 100
            else:
                change = 0
                change_percent = 0
            
            watchlist_highlights.append({
                "symbol": symbol, 
                "name": info.get('shortName', symbol), 
                "price": round(price, 2) if price else 'N/A',
                "change": round(change, 2), 
                "change_percent": round(change_percent, 2),
                "graph_data": generate_sparkline_data()
            })
        return {
            "success": True,
            "data_source": "yfinance-live",
            "watchlist_highlights": watchlist_highlights,
            "portfolio_summary": {"total_value": 142568.34, "daily_change": 1245.89, "total_return": 24819.67}
        }
    except Exception as e:
        print(f"Dashboard data fetch failed: {e}")
        return {
            "success": True,
            "data_source": "error-fallback",
            "watchlist_highlights": [],
            "portfolio_summary": {"total_value": 0, "daily_change": 0, "total_return": 0}
        }

def get_financial_news():
    api_key = os.environ.get("GNEWS_API_KEY")
    if not api_key:
        return None  # Just return None to indicate failure
    
    url = f"https://gnews.io/api/v4/top-headlines?category=business&lang=en&country=in&max=10&apikey={api_key}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        articles = response.json().get('articles', [])
        return articles[:5]  # return just the list
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news: {e}")
        return None


def get_sector_growth_data():
    try:
        sector_indices = {
            "Technology": "^CNXIT", "Financials": "^CNXFIN", "Healthcare": "^CNXPHARMA",
            "Consumer": "^CNXFMCG", "Industrials": "^CNXINFRA", "Energy": "^CNXENERGY",
            "Materials": "^CNXMETAL", "Real Estate": "^CNXREALTY",
            "Telecom": "BHARTIARTL.NS", "Utilities": "POWERGRID.NS"
        }
        data = yf.Tickers(list(sector_indices.values()))
        sector_performance = []
        for sector, symbol in sector_indices.items():
            info = data.tickers.get(symbol, {}).info or {}
            price = info.get('regularMarketPrice')
            prev_close = info.get('previousClose')
            
            if price and prev_close and prev_close != 0:
                change_percent = (price / prev_close - 1) * 100
            else:
                change_percent = 0.0
            
            sector_performance.append({"name": sector, "change": round(change_percent, 2)})
        
        sector_performance.sort(key=lambda x: x['change'], reverse=True)
        return {"success": True, "data": sector_performance[:8]}  # Top 8 sectors
    except Exception as e:
        print(f"Sector data fetch failed: {e}")
        return {"success": False, "error": "Failed to fetch sector data."}

def get_watchlist_data(symbols: list):
    try:
        watchlist_data = {}
        valid_symbols = [s for s in symbols if s in get_supported_symbols()]
        data = yf.Tickers(valid_symbols)
        
        for symbol in valid_symbols:
            ticker = data.tickers[symbol]
            hist = ticker.history(period="1mo", interval="1d")
            info = ticker.info
            price = info.get('regularMarketPrice')
            prev_close = info.get('previousClose')
            
            if price and prev_close:
                change = price - prev_close
                change_percent = (change / prev_close) * 100
            else:
                change = 0
                change_percent = 0

            watchlist_data[symbol] = {
                "symbol": symbol,
                "name": info.get('shortName', symbol),
                "price": price,
                "change": round(change, 2),
                "change_percent": round(change_percent, 2),
                "chart_data": [{"date": date.date().isoformat(), "price": close_price} for date, close_price in hist['Close'].items()]
            }
        return {"success": True, "data": watchlist_data}
    except Exception as e:
        print(f"Watchlist data fetch failed: {e}")
        return {"success": False, "error": "Failed to fetch watchlist data."}

# --- MAIN EXECUTION ---
if __name__ == '__main__':
    stock_to_predict = "RELIANCE.NS"
    prediction_result = predict_stock_prices(stock_to_predict, days=10)
    
    print("\n\n================ PREDICTION RESULT ================")
    print(json.dumps(prediction_result, indent=2))
    print("=================================================")