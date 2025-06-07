import upstox_client
import os
import json
from datetime import datetime

# Use absolute paths to avoid issues on Linux servers
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(BASE_DIR, "upstox_token.json")

def get_valid_api_client():
    if not os.path.exists(TOKEN_FILE):
        return None
    
    try:
        with open(TOKEN_FILE, "r") as f:
            token_info = json.load(f)
        
        configuration = upstox_client.Configuration()
        configuration.access_token = token_info.get("access_token")
        return upstox_client.ApiClient(configuration)
    except (json.JSONDecodeError, IOError):
        return None

def fetch_portfolio_data():
    client = get_valid_api_client()
    if not client:
        return {"success": False, "error": "No active session found. Please login."}

    try:
        portfolio_api = upstox_client.PortfolioApi(client)
        
        # API calls
        holdings_resp = portfolio_api.get_holdings("v2").to_dict()
        positions_resp = portfolio_api.get_positions("v2").to_dict()
        
        holdings = holdings_resp.get('data') or []
        positions = positions_resp.get('data') or []
        
        # Safer calculation logic
        total_value = 0
        for h in holdings:
            lp = float(h.get('last_price') or 0)
            qty = int(h.get('quantity') or 0)
            total_value += (lp * qty)
        
        return {
            "success": True,
            "summary": {
                "total_value": round(total_value, 2),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            },
            "holdings": holdings,
            "positions": positions
        }
    except Exception as e:
        # Log the actual error to your Linux console/logs
        print(f"Upstox API Error: {str(e)}")
        return {"success": False, "error": "Failed to fetch data from Upstox."}