import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from bokeh.plotting import figure, show, output_file
from bokeh.models import ColumnDataSource, HoverTool, NumeralTickFormatter
import math
import os
import webbrowser
from datetime import datetime, timedelta
import upstox_client
from upstox_client.rest import ApiException
import traceback
import urllib.parse
import requests
import gzip
import io
import json
import logging 
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from urllib.parse import urlparse, parse_qs

# Configure logging to show debug messages
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')

# --- Environment Variable Check ---
print(f"UPSTOX_API_KEY1: {os.environ.get('UPSTOX_API_KEY1')}")
print(f"UPSTOX_API_SECRET1: {os.environ.get('UPSTOX_API_SECRET1')}")
print(f"UPSTOX_REDIRECT_URI1: {os.environ.get('UPSTOX_REDIRECT_URI1')}")
print(f"UPSTOX_INSTRUMENT_KEY: {os.environ.get('UPSTOX_INSTRUMENT_KEY', 'NSE_EQ|INE585B01010')}")
print("------------------------------------")

# --- Configuration ---
UPSTOX_API_KEY = os.environ.get("UPSTOX_API_KEY1")
UPSTOX_API_SECRET = os.environ.get("UPSTOX_API_SECRET1")
UPSTOX_REDIRECT_URI = os.environ.get("UPSTOX_REDIRECT_URI1")
UPSTOX_USERNAME = os.environ.get("UPSTOX_USERNAME")
UPSTOX_PASSWORD = os.environ.get("UPSTOX_PASSWORD")
CHROMEDRIVER_PATH = os.environ.get("CHROMEDRIVER_PATH", "/usr/local/bin/chromedriver")

DATA_INTERVAL = "day"
HISTORICAL_YEARS = 5
TARGET_COLUMN = "close"
TRAIN_SPLIT_RATIO = 0.8
TIME_STEPS = 60
LSTM_UNITS_1 = 50
LSTM_UNITS_2 = 50
DENSE_UNITS = 25
EPOCHS = 10
BATCH_SIZE = 32
FUTURE_DAYS_TO_PREDICT = 10
PLOT_FILENAME = "lstm_prediction_plot.html"
INSTRUMENT_MASTER_URL = "https://assets.upstox.com/market-quote/instruments/exchange/complete.csv.gz"
DEFAULT_INSTRUMENT_KEY = "NSE_EQ|INE585B01010"

# --- Global variables ---
current_token_info = None
instrument_df = None
TOKEN_FILE = "upstox_token.json"

# --- Token Management Functions ---
def save_token_info(token_info):
    """Saves token information to a JSON file."""
    try:
        with open(TOKEN_FILE, "w") as f:
            if "expires_at" in token_info and isinstance(token_info["expires_at"], datetime):
                token_info["expires_at"] = token_info["expires_at"].isoformat()
            json.dump(token_info, f, indent=4)
        print(f"Token information saved to {TOKEN_FILE}")
    except Exception as e:
        print(f"Error saving token info: {e}")

def load_token_info():
    """Loads token information from a JSON file."""
    if not os.path.exists(TOKEN_FILE):
        print(f"Token file {TOKEN_FILE} not found.")
        return None
    try:
        with open(TOKEN_FILE, "r") as f:
            token_info = json.load(f)
            if "expires_at" in token_info and isinstance(token_info["expires_at"], str):
                token_info["expires_at"] = datetime.fromisoformat(token_info["expires_at"])
            print(f"Token information loaded from {TOKEN_FILE}")
            return token_info
    except Exception as e:
        print(f"Error loading token info: {e}")
        return None

# --- Upstox Authentication & Token Management ---
def get_upstox_auth_url(api_key, redirect_uri, state=None):
    """Constructs the Upstox V2 authorization URL."""
    if not all([api_key, redirect_uri]):
        raise ValueError("API Key and Redirect URI must be provided.")
    base_url = "https://api.upstox.com/v2/login/authorization/dialog"
    params = {"client_id": api_key, "redirect_uri": redirect_uri, "response_type": "code"}
    if state: params["state"] = state
    query_string = urllib.parse.urlencode(params)
    auth_url = f"{base_url}?{query_string}"
    print("--- Debugging get_upstox_auth_url (Manual Construction) ---")
    print(f"Generated Auth URL: {auth_url}")
    print("---------------------------------------------------------")
    return auth_url

def exchange_code_for_token(api_key, api_secret, redirect_uri, code):
    """Exchanges the authorization code for tokens."""
    if not all([api_key, api_secret, redirect_uri, code]):
        raise ValueError("API Key, Secret, Redirect URI, and Code are required.")
    api_version = "v2"
    temp_config = upstox_client.Configuration()
    login_api = upstox_client.LoginApi(upstox_client.ApiClient(temp_config))
    try:
        print("Exchanging authorization code for tokens...")
        token_response = login_api.token(api_version, code=code, client_id=api_key, client_secret=api_secret, redirect_uri=redirect_uri, grant_type="authorization_code")
        access_token = getattr(token_response, 'access_token', None)
        if not access_token: raise ValueError("Access token not found in response.")
        refresh_token = getattr(token_response, 'refresh_token', None)
        expires_in = getattr(token_response, 'expires_in', 3600)
        expires_at = datetime.now() + timedelta(seconds=expires_in)
        print("Successfully obtained access token.")
        if not refresh_token: print("Warning: Refresh token not provided.")
        return {"access_token": access_token, "refresh_token": refresh_token, "expires_at": expires_at, "api_key": api_key, "api_secret": api_secret}
    except ApiException as e:
        print(f"API Error exchanging code: Status={e.status}, Body={e.body}")
        return None
    except Exception as e:
        print(f"Unexpected error during token exchange: {e}")
        traceback.print_exc()
        return None

def refresh_access_token(refresh_token_data):
    """Uses a refresh token to get a new access token."""
    if not refresh_token_data or not refresh_token_data.get("refresh_token"):
        print("Error: No valid refresh token available.")
        return None
    api_key = refresh_token_data["api_key"]
    api_secret = refresh_token_data["api_secret"]
    current_refresh_token = refresh_token_data["refresh_token"]
    api_version = "v2"
    temp_config = upstox_client.Configuration()
    login_api = upstox_client.LoginApi(upstox_client.ApiClient(temp_config))
    try:
        print("Attempting to refresh access token...")
        token_response = login_api.token(api_version, client_id=api_key, client_secret=api_secret, grant_type="refresh_token", refresh_token=current_refresh_token)
        new_access_token = getattr(token_response, 'access_token', None)
        if not new_access_token: raise ValueError("Refresh response did not contain access token.")
        new_refresh_token = getattr(token_response, 'refresh_token', current_refresh_token)
        new_expires_in = getattr(token_response, 'expires_in', 3600)
        new_expires_at = datetime.now() + timedelta(seconds=new_expires_in)
        print("Successfully refreshed access token.")
        return {"access_token": new_access_token, "refresh_token": new_refresh_token, "expires_at": new_expires_at, "api_key": api_key, "api_secret": api_secret}
    except ApiException as e:
        print(f"API Error refreshing token: Status={e.status}, Body={e.body}")
        if e.status in [400, 401]: print("Refresh token invalid/expired. Re-authentication needed.")
        return None
    except Exception as e:
        print(f"Unexpected error during token refresh: {e}")
        traceback.print_exc()
        return None

def get_valid_api_client():
    """Checks token validity, refreshes if needed, returns authenticated API client."""
    global current_token_info

    if current_token_info is None:
        current_token_info = load_token_info()

    if not current_token_info or not current_token_info.get("access_token"):
        print("DEBUG: get_valid_api_client - No valid token information found. Initial authentication required.")
        return None

    expires_at = current_token_info.get("expires_at", datetime.min)
    if isinstance(expires_at, str):
        try:
            expires_at = datetime.fromisoformat(expires_at)
        except ValueError:
            print("Warning: \'expires_at\' in token file is not a valid ISO format string. Treating as expired.")
            expires_at = datetime.min

    if datetime.now() >= (expires_at - timedelta(seconds=300)):
        print("Access token expired or nearing expiry. Attempting refresh...")
        if not current_token_info.get("refresh_token"):
            print("No refresh token available. Re-authentication needed.")
            current_token_info = None
            return None

        refreshed_info = refresh_access_token(current_token_info)
        if refreshed_info:
            print("Token refresh successful. Saving new token info.")
            current_token_info = refreshed_info
            save_token_info(current_token_info)
        else:
            print("Token refresh failed. Re-authentication needed.")
            current_token_info = None
            return None
    else:
        print("Access token is valid and not nearing expiry.")

    try:
        configuration = upstox_client.Configuration()
        configuration.access_token = current_token_info["access_token"]
        api_client = upstox_client.ApiClient(configuration)
        print("API client configured with valid access token.")
        return api_client
    except Exception as e:
        print(f"Failed to configure API client: {e}")
        return None

# --- Selenium-assisted Authorization (Optional) ---
def get_auth_code_selenium(api_key, redirect_uri, username, password):
    """Automates the process of getting the authorization code using Selenium."""
    print("Attempting to get authorization code via Selenium...")
    service = Service(CHROMEDRIVER_PATH)
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = None
    try:
        driver = webdriver.Chrome(service=service, options=options)
        auth_url = get_upstox_auth_url(api_key, redirect_uri)
        driver.get(auth_url)

        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "email"))
        )

        driver.find_element(By.ID, "email").send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)

        driver.find_element(By.ID, "login-button").click()

        WebDriverWait(driver, 60).until(EC.url_contains(redirect_uri))
        current_url = driver.current_url
        parsed_url = urlparse(current_url)
        query_params = parse_qs(parsed_url.query)

        auth_code = query_params.get("code", [None])[0]
        if auth_code:
            print(f"Successfully obtained authorization code: {auth_code}")
            return auth_code
        else:
            print("Authorization code not found in redirect URL.")
            return None

    except TimeoutException:
        print("Timeout waiting for page elements or redirection. Manual intervention might be needed.")
        return None
    except NoSuchElementException as e:
        print(f"Could not find element: {e}. Page structure might have changed.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during Selenium automation: {e}")
        traceback.print_exc()
        return None
    finally:
        if driver:
            driver.quit()

# --- Instrument Lookup (CSV Based) ---
def load_instrument_master():
    """Downloads and loads the Upstox NSE Instrument Master CSV into a DataFrame."""
    global instrument_df
    if instrument_df is not None:
        print("DEBUG: Instrument master already loaded.")
        return True

    print(f"DEBUG: Downloading Instrument Master from {INSTRUMENT_MASTER_URL}...")
    try:
        response = requests.get(INSTRUMENT_MASTER_URL, stream=True)
        response.raise_for_status()

        with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as gz_file:
            instrument_df = pd.read_csv(gz_file)
            print(f"DEBUG: Successfully loaded {len(instrument_df)} instruments from CSV.")
            required_cols = ["instrument_key", "tradingsymbol", "name", "exchange", "instrument_type"]
            if not all(col in instrument_df.columns for col in required_cols):
                print(f"Error: Instrument master CSV is missing required columns: {required_cols}")
                instrument_df = None
                return False
            return True

    except requests.exceptions.RequestException as e:
        print(f"Error downloading instrument master: {e}")
        instrument_df = None
        return False
    except gzip.BadGzipFile:
        print("Error: Downloaded file is not a valid Gzip file.")
        instrument_df = None
        return False
    except pd.errors.ParserError as e:
        print(f"Error parsing instrument master CSV: {e}")
        instrument_df = None
        return False
    except Exception as e:
        print(f"Unexpected error loading instrument master: {e}")
        traceback.print_exc()
        instrument_df = None
        return False

def find_instrument_key(search_query):
    """Searches for an instrument key in the loaded Instrument Master DataFrame.
    Returns a tuple of (instrument_key, display_name) or None."""
    global instrument_df
    print(f"DEBUG: Searching for instrument key for query: \'{search_query}\' in CSV...")

    if instrument_df is None:
        if not load_instrument_master():
            print("Error: Failed to load instrument master. Cannot search.")
            return None, None # Return None for both key and name

    try:
        search_query_upper = search_query.upper()

        nse_eq_df = instrument_df[
            (instrument_df["exchange"] == "NSE_EQ") &
            (instrument_df["instrument_type"] == "EQUITY")
        ].copy()

        if nse_eq_df.empty:
            print("Warning: No NSE Equity instruments found in the master file.")
            return None, None

        nse_eq_df["tradingsymbol_upper"] = nse_eq_df["tradingsymbol"].str.upper()

        exact_match = nse_eq_df[nse_eq_df["tradingsymbol_upper"] == search_query_upper]
        if not exact_match.empty:
            instrument_key = exact_match.iloc[0]["instrument_key"]
            display_name = exact_match.iloc[0]["tradingsymbol"]
            print(f"DEBUG: Found exact symbol match (NSE_EQ): {instrument_key}")
            return instrument_key, display_name

        nse_eq_df["name_upper"] = nse_eq_df["name"].str.upper()
        partial_match = nse_eq_df[nse_eq_df["name_upper"].str.contains(search_query_upper, na=False)]
        if not partial_match.empty:
            instrument_key = partial_match.iloc[0]["instrument_key"]
            display_name = partial_match.iloc[0]["name"] # Use full name for partial match
            print(f"Warning: Exact symbol match not found for \'{search_query}\'. Using partial name match: {instrument_key}")
            return instrument_key, display_name

        print(f"Error: No suitable NSE Equity instrument found for query \'{search_query}\'.")
        return None, None

    except KeyError as e:
        print(f"Error: Missing expected column in instrument master DataFrame: {e}")
        return None, None
    except Exception as e:
        print(f"Unexpected error during instrument search in CSV: {e}")
        traceback.print_exc()
        return None, None

# --- Upstox Data Fetching ---

def fetch_upstox_data(instrument_key, interval, from_date_str, to_date_str):
    """Fetches historical candle data from Upstox API v2."""
    try:
        api_client = get_valid_api_client()
        if api_client is None:
            print("API client is not valid. Cannot fetch historical data.")
            return None

        history_api = upstox_client.HistoryApi(api_client)
        api_response = history_api.get_historical_candle_data(
            instrument_key,
            interval,
            to_date_str,
            from_date_str
        )
        print(f"DEBUG: Fetched {len(api_response.data.candles)} candles.")
        candles = api_response.data.candles

        # --- IMPORTANT: This line was added to fix 6-column vs 7-column mismatch ---
        logging.debug(f"Raw candles data (first 2 entries): {candles[:2]}")

        df = pd.DataFrame([candle[:6] for candle in candles], columns=["date", "open", "high", "low", "close", "volume"])
        df["date"] = pd.to_datetime(df["date"])
        df.set_index("date", inplace=True)
        return df
    except ApiException as e:
        print(f"API Error fetching historical data: Status={e.status}, Body={e.body}")
        return None
    except Exception as e:
        print(f"Unexpected error fetching historical data: {e}")
        traceback.print_exc()
        return None

# --- Data Preprocessing ---
def create_sequences(data, time_steps):
    X, y = [], []
    for i in range(len(data) - time_steps):
        X.append(data[i:(i + time_steps), 0])
        y.append(data[i + time_steps, 0])
    return np.array(X), np.array(y)

# --- Model Training and Prediction ---
def train_and_predict_lstm(df, target_column, time_steps, lstm_units_1, lstm_units_2, dense_units, epochs, batch_size, future_days):
    """Trains an LSTM model and predicts future stock prices."""
    data = df[target_column].values.reshape(-1, 1)
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data)

    X, y = create_sequences(scaled_data, time_steps)
    X = X.reshape(X.shape[0], X.shape[1], 1)

    # Split data into training and testing sets
    train_size = int(len(X) * TRAIN_SPLIT_RATIO)
    X_train, X_test = X[:train_size], X[train_size:]
    y_train, y_test = y[:train_size], y[train_size:]

    # Build LSTM model
    model = Sequential()
    model.add(LSTM(units=lstm_units_1, return_sequences=True, input_shape=(X.shape[1], 1)))
    model.add(LSTM(units=lstm_units_2))
    model.add(Dense(units=dense_units, activation='relu'))
    model.add(Dense(units=1))
    model.compile(optimizer='adam', loss='mean_squared_error')

    # Train model
    print("Training LSTM model...")
    model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size, verbose=1)
    print("LSTM model training complete.")

    # Make predictions on test data
    predictions = model.predict(X_test)
    predictions = scaler.inverse_transform(predictions)

    # Evaluate model
    rmse = math.sqrt(mean_squared_error(scaler.inverse_transform(y_test.reshape(-1, 1)), predictions))
    mae = mean_absolute_error(scaler.inverse_transform(y_test.reshape(-1, 1)), predictions)
    print(f"Test RMSE: {rmse:.2f}")
    print(f"Test MAE: {mae:.2f}")

    # Predict future prices
    last_sequence = scaled_data[len(scaled_data) - time_steps:].reshape(1, time_steps, 1)
    future_predictions = []
    current_prediction_sequence = last_sequence

    for _ in range(future_days):
        next_prediction = model.predict(current_prediction_sequence)[0, 0]
        future_predictions.append(next_prediction)
        # --- IMPORTANT: Reshape next_prediction to 3D for np.append ---
        current_prediction_sequence = np.append(
            current_prediction_sequence[:, 1:, :],
            np.reshape(next_prediction, (1, 1, 1)), # Reshape next_prediction to (1, 1, 1)
            axis=1
        )

    future_predictions = scaler.inverse_transform(np.array(future_predictions).reshape(-1, 1))
    return predictions, future_predictions, df.index[-len(predictions):], df.index[-1]

# --- Plotting Function ---
def plot_predictions(df_index, actual_prices, predicted_prices, future_dates, future_predictions, plot_filename):
    """Generates an interactive Bokeh plot of actual, predicted, and future prices."""
    output_file(plot_filename)

    # Create a ColumnDataSource for Bokeh
    source = ColumnDataSource(data={
        'date': df_index,
        'actual': actual_prices,
        'predicted': predicted_prices.flatten()
    })

    # Create a ColumnDataSource for future predictions
    future_source = ColumnDataSource(data={
        'date': future_dates,
        'future_predicted': future_predictions.flatten()
    })

    # Create the plot
    p = figure(x_axis_type='datetime', title='Stock Price Prediction', height=400, width=800)
    p.xaxis.axis_label = 'Date'
    p.yaxis.axis_label = 'Price'

    # Add lines for actual and predicted prices
    p.line(x='date', y='actual', legend_label='Actual Prices', line_color='blue', source=source)
    p.line(x='date', y='predicted', legend_label='Predicted Prices (Test Set)', line_color='red', line_dash='dashed', source=source)
    p.line(x='date', y='future_predicted', legend_label='Future Predicted Prices', line_color='green', line_dash='dotted', source=future_source)

    # Add hover tool
    hover = HoverTool(tooltips=[
        ('Date', '@date{%F}' ),
        ('Actual', '@actual{0.00}' ),
        ('Predicted', '@predicted{0.00}' ),
        ('Future Predicted', '@future_predicted{0.00}' )
    ], formatters={'@date': 'datetime'}) # Format date for hover
    p.add_tools(hover)

    # Format Y-axis to display currency
    p.yaxis.formatter = NumeralTickFormatter(format='0,0.00')

    show(p)
    print(f"Plot saved to {plot_filename}")

# --- Main Prediction Service Functions ---
def predict_stock_prices(stock_symbol, days):
    """Main function to orchestrate stock price prediction."""
    try:
        # 1. Find Instrument Key
        instrument_key, display_name = find_instrument_key(stock_symbol)
        if not instrument_key:
            return {"success": False, "error": f"Could not find instrument for symbol: {stock_symbol}"}

        # 2. Define Date Range for Historical Data
        to_date = datetime.now()
        from_date = to_date - timedelta(days=HISTORICAL_YEARS * 365) # Fetch 5 years of data

        # 3. Fetch Historical Data
        df = fetch_upstox_data(instrument_key, DATA_INTERVAL, from_date.strftime("%Y-%m-%d"), to_date.strftime("%Y-%m-%d"))
        if df is None or df.empty:
            return {"success": False, "error": f"Could not fetch historical data for {display_name} ({instrument_key})."}

        # 4. Train Model and Predict
        predictions, future_predictions, test_dates, last_actual_date = train_and_predict_lstm(
            df, TARGET_COLUMN, TIME_STEPS, LSTM_UNITS_1, LSTM_UNITS_2, DENSE_UNITS, EPOCHS, BATCH_SIZE, days
        )

        # 5. Generate Future Dates for Plotting
        future_dates = [last_actual_date + timedelta(days=i) for i in range(1, days + 1)]

        # 6. Generate Plot
        plot_predictions(df.index, df[TARGET_COLUMN].values, predictions, future_dates, future_predictions, PLOT_FILENAME)

        # 7. Prepare Results for API Response
        predicted_prices_list = future_predictions.flatten().tolist()
        future_dates_list = [d.strftime("%Y-%m-%d") for d in future_dates]

        return {
            "success": True,
            "symbol": display_name,
            "instrument_key": instrument_key,
            "predicted_prices": predicted_prices_list,
            "future_dates": future_dates_list,
            "plot_file": PLOT_FILENAME,
            "message": "Stock price prediction generated successfully."
        }

    except Exception as e:
        traceback.print_exc()
        return {"success": False, "error": f"An unexpected error occurred: {str(e)}"}

# --- Updated get_supported_symbols function ---
def get_supported_symbols():
    """Returns a list of supported stock symbols (example: top N from instrument master)."""
    global instrument_df
    logging.debug("Attempting to get supported symbols.")

    if instrument_df is None:
        logging.info("Instrument master not loaded. Attempting to load it.")
        if not load_instrument_master():
            logging.error("Failed to load instrument master for symbols endpoint.")
            # Return an error dictionary consistent with API error responses
            return {"success": False, "error": "Failed to load instrument master."}

    try:
        # We are no longer using the MarketQuoteApi directly here as it doesn't have a method
        # to get all instruments in this manner. Instead, we use the loaded instrument_df.
        
        # Filter for NSE Equity symbols from the loaded instrument_df
        nse_eq_symbols_data = instrument_df[
            (instrument_df["exchange"] == "NSE_EQ") &
            (instrument_df["instrument_type"] == "EQUITY")
        ].head(10) # Get top 10 NSE Equity symbols

        if nse_eq_symbols_data.empty:
            logging.warning("No NSE Equity symbols found after filtering in instrument master.")
            return {"success": True, "symbols": [], "message": "No NSE Equity symbols found."}

        formatted_symbols = []
        for index, row in nse_eq_symbols_data.iterrows():
            formatted_symbols.append({
                "symbol": row["tradingsymbol"],
                "instrument_key": row["instrument_key"],
                "exchange": row["exchange"]
            })
        
        logging.debug(f"Successfully processed {len(formatted_symbols)} supported symbols from local CSV.")
        return {"success": True, "symbols": formatted_symbols, "message": "Supported symbols retrieved successfully."}

    except Exception as e:
        logging.error(f"Unexpected error processing supported symbols from local CSV: {e}")
        traceback.print_exc()
        return {"success": False, "error": f"An error occurred while fetching supported symbols from local data: {str(e)}"}

