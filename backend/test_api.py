import requests
import json

BASE_URL = "http://127.0.0.1:5000/api"

# --- User API Endpoints ---
def test_user_api():
    print("--- Testing User API Endpoints ---")

    # 1. Create a new user
    print("\nAttempting to create a new user...")
    create_payload = {"username": "testuser_api", "email": "test_api@example.com"}
    create_response = requests.post(f"{BASE_URL}/users", json=create_payload)
    if create_response.status_code == 201:
        user_data = create_response.json()
        print(f"User created successfully:\n{json.dumps(user_data, indent=2)}")
        user_id = user_data["id"]
    else:
        print(f"Failed to create user: {create_response.status_code} {create_response.text}")
        user_id = None

    if user_id:
        # 2. Get all users
        print("\nAttempting to get all users...")
        get_all_response = requests.get(f"{BASE_URL}/users")
        if get_all_response.status_code == 200:
            print(f"All users retrieved successfully:\n{json.dumps(get_all_response.json(), indent=2)}")
        else:
            print(f"Failed to get all users: {get_all_response.status_code} {get_all_response.text}")

        # 3. Get specific user by ID
        print(f"\nAttempting to get user with ID: {user_id}...")
        get_single_response = requests.get(f"{BASE_URL}/users/{user_id}")
        if get_single_response.status_code == 200:
            print(f"Specific user retrieved successfully:\n{json.dumps(get_single_response.json(), indent=2)}")
        else:
            print(f"Failed to get user {user_id}: {get_single_response.status_code} {get_single_response.text}")

        # 4. Update user
        print(f"\nAttempting to update user with ID: {user_id}...")
        update_payload = {"username": "updated_testuser_api", "email": "updated_test_api@example.com"}
        update_response = requests.put(f"{BASE_URL}/users/{user_id}", json=update_payload)
        if update_response.status_code == 200:
            print(f"User updated successfully:\n{json.dumps(update_response.json(), indent=2)}")
        else:
            print(f"Failed to update user {user_id}: {update_response.status_code} {update_response.text}")

        # 5. Delete user
        print(f"\nAttempting to delete user with ID: {user_id}...")
        delete_response = requests.delete(f"{BASE_URL}/users/{user_id}")
        if delete_response.status_code == 204:
            print(f"User with ID {user_id} deleted successfully (Status: {delete_response.status_code})")
        else:
            print(f"Failed to delete user {user_id}: {delete_response.status_code} {delete_response.text}")

        # 6. Verify deletion (expecting 404)
        print(f"\nVerifying deletion for user with ID: {user_id} (expecting 404)...")
        verify_delete_response = requests.get(f"{BASE_URL}/users/{user_id}")
        if verify_delete_response.status_code == 404:
            print(f"Verification successful: User not found (Status: {verify_delete_response.status_code}).")
        else:
            print(f"Verification failed: Expected 404, got {verify_delete_response.status_code} {verify_delete_response.text}")
    else:
        print("Skipping user API tests due to user creation failure.")

    print("\n--- User API testing complete ---\n")

# --- Prediction API Endpoints ---
def test_prediction_api():
    print("--- Testing Prediction API Endpoints ---")

    # 1. Health Check
    print("\nAttempting health check...")
    health_response = requests.get(f"{BASE_URL}/prediction/health")
    if health_response.status_code == 200:
        print(f"Health check successful:\n{json.dumps(health_response.json(), indent=2)}")
    else:
        print(f"Health check failed: {health_response.status_code} {health_response.text}")

    # 2. Get Supported Symbols
    print("\nAttempting to get supported symbols...")
    symbols_response = requests.get(f"{BASE_URL}/prediction/symbols")
    if symbols_response.status_code == 200:
        symbols_data = symbols_response.json()
        print(f"Supported symbols retrieved successfully:\n{json.dumps(symbols_data, indent=2)}")
        
        # Select the first symbol from the list for prediction testing
        if symbols_data and symbols_data.get('symbols'):
            selected_symbol_dict = symbols_data['symbols'][0]
            # --- IMPORTANT CHANGE HERE: Extract ONLY the 'symbol' string ---
            selected_symbol_str = selected_symbol_dict['symbol']
            print(f"Using '{selected_symbol_str}' for prediction test.")
        else:
            print("No symbols returned to test prediction with.")
            selected_symbol_str = None
    else:
        print(f"Error getting supported symbols: {symbols_response.status_code} {symbols_response.reason}")
        print(f"No response content")
        selected_symbol_str = None # Set to None if symbols not retrieved
    
    # 3. Predict Stock Prices (if a symbol was retrieved)
    if selected_symbol_str:
        num_days_to_predict = 5
        print(f"\nAttempting to predict stock prices for {selected_symbol_str} for {num_days_to_predict} days...")
        predict_payload = {
            'stock_symbol': selected_symbol_str, # Use the extracted string
            'days': num_days_to_predict
        }
        predict_response = requests.post(f"{BASE_URL}/prediction/predict", json=predict_payload)
        if predict_response.status_code == 200:
            print(f"Stock prediction successful:\n{json.dumps(predict_response.json(), indent=2)}")
        else:
            print(f"Error predicting stock prices: {predict_response.status_code} {predict_response.reason}")
            try:
                print(f"Response content: {json.dumps(predict_response.json(), indent=2)}")
            except json.JSONDecodeError:
                print(f"No response content")
                print(predict_response.text) # Print raw text if not JSON

    # 4. Predict with invalid 'days'
    print("\nAttempting prediction with invalid 'days' (expecting 400 Bad Request)...")
    invalid_days_payload = {
        'stock_symbol': 'RELIANCE', # Use a valid symbol, but invalid days
        'days': 0 # Invalid days
    }
    invalid_days_response = requests.post(f"{BASE_URL}/prediction/predict", json=invalid_days_payload)
    if invalid_days_response.status_code == 400:
        print(f"Test successful: Received {invalid_days_response.status_code} Bad Request for invalid 'days'.")
        print(f"{json.dumps(invalid_days_response.json(), indent=2)}")
    else:
        print(f"Unexpected HTTP error during invalid days test: {invalid_days_response.status_code}")
        try:
            print(f"Response content: {json.dumps(invalid_days_response.json(), indent=2)}")
        except json.JSONDecodeError:
            print(f"Response content (raw): {invalid_days_response.text}")


    print("\n--- Prediction API testing complete ---")

if __name__ == "__main__":
    test_user_api()
    test_prediction_api()
