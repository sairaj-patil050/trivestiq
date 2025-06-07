import os
import sys
import webbrowser
from urllib.parse import urlparse, parse_qs
import time

# Adjust path to import from src.prediction_service
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
from prediction_service import (
    get_upstox_auth_url,
    exchange_code_for_token,
    save_token_info,
    get_valid_api_client # Just to confirm it works later
)

# Load environment variables
UPSTOX_API_KEY = os.environ.get("UPSTOX_API_KEY1")
UPSTOX_API_SECRET = os.environ.get("UPSTOX_API_SECRET1")
UPSTOX_REDIRECT_URI = os.environ.get("UPSTOX_REDIRECT_URI1")
# UPSTOX_USERNAME = os.environ.get("UPSTOX_USERNAME") # Only needed for Selenium
# UPSTOX_PASSWORD = os.environ.get("UPSTOX_PASSWORD") # Only needed for Selenium

def run_manual_auth():
    print("--- Upstox Manual Authentication Flow ---")

    if not all([UPSTOX_API_KEY, UPSTOX_API_SECRET, UPSTOX_REDIRECT_URI]):
        print("Error: UPSTOX_API_KEY1, UPSTOX_API_SECRET1, and UPSTOX_REDIRECT_URI1 environment variables must be set.")
        print("Please set them before running this script.")
        return

    auth_url = get_upstox_auth_url(UPSTOX_API_KEY, UPSTOX_REDIRECT_URI)

    print(f"\n1. Please open this URL in your web browser to authorize Upstox:")
    print(f"\n{auth_url}\n")
    webbrowser.open(auth_url)

    print("2. After logging in and authorizing, you will be redirected to:")
    print(f"   {UPSTOX_REDIRECT_URI}")
    print("   The URL in your browser's address bar will look like:")
    print(f"   {UPSTOX_REDIRECT_URI}?code=YOUR_AUTH_CODE&state=SOME_STATE")
    print("\n3. Copy the 'code' value from that URL and paste it here:")

    auth_code = input("Enter authorization code: ").strip()

    if not auth_code:
        print("No authorization code entered. Exiting.")
        return

    print(f"\nAttempting to exchange code for token...")
    token_info = exchange_code_for_token(UPSTOX_API_KEY, UPSTOX_API_SECRET, UPSTOX_REDIRECT_URI, auth_code)

    if token_info:
        save_token_info(token_info)
        print("\nAuthentication successful! Token saved to upstox_token.json.")
        print("\nVerifying API client with new token...")
        api_client = get_valid_api_client()
        if api_client:
            print("API client successfully initialized with the new token.")
        else:
            print("Warning: API client could not be initialized after saving token.")
    else:
        print("\nAuthentication failed. Please check your API key, secret, redirect URI, and the entered code.")

if __name__ == "__main__":
    run_manual_auth()