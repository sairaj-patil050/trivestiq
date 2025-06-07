# In generate_token.py (Simple Version - No Refresh Token Check)
import os
import upstox_client
from dotenv import load_dotenv
import webbrowser
import json
from datetime import datetime, timedelta

load_dotenv()
API_KEY = os.getenv("UPSTOX_API_KEY1")
API_SECRET = os.getenv("UPSTOX_API_SECRET1")
REDIRECT_URI = os.getenv("UPSTOX_REDIRECT_URI1")

if not all([API_KEY, API_SECRET, REDIRECT_URI]):
    print("Error: Missing API credentials in .env file.")
    exit()

login_url = f"https://api.upstox.com/v2/login/authorization/dialog?response_type=code&client_id={API_KEY}&redirect_uri={REDIRECT_URI}"
print(f"\nOpening login URL:\n{login_url}\n")
webbrowser.open(login_url)

auth_code = input("Paste the full redirected URL (or just the 'code' value) here: ").strip()
if "code=" in auth_code:
    auth_code = auth_code.split('code=')[1].split('&')[0]

print(f"\nUsing authorization code: {auth_code}")

try:
    config = upstox_client.Configuration()
    api_instance = upstox_client.LoginApi(upstox_client.ApiClient(config))
    response = api_instance.token(
        api_version="v2",
        code=auth_code,
        client_id=API_KEY,
        client_secret=API_SECRET,
        redirect_uri=REDIRECT_URI,
        grant_type="authorization_code",
    )
    
    # Save only the access token
    token_data = { "access_token": response.access_token }

    with open("upstox_token.json", "w") as token_file:
        json.dump(token_data, token_file, indent=4)
    
    print("\nSUCCESS! New temporary access token saved to 'upstox_token.json'.")

except Exception as e:
    print(f"\nAn error occurred while fetching the token: {e}")