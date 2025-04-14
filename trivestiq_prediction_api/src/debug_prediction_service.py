import os
import sys
import inspect
from pathlib import Path

# Add the directory containing prediction_service.py to the Python path
# This assumes debug_prediction_service.py is in the same 'src' folder as prediction_service.py
current_file_path = Path(__file__).resolve()
parent_dir = current_file_path.parent
sys.path.insert(0, str(parent_dir))

try:
    # Import the entire module so we can refer to its global variables via 'prediction_service.'
    import prediction_service
    print("Successfully imported prediction_service module.")
except ImportError as e:
    print(f"ERROR: Could not import prediction_service.py. Check your path and file name. Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"ERROR: An unexpected error occurred during import of prediction_service.py: {e}")
    sys.exit(1)


print("\n--- Testing load_instrument_master directly ---")
# Reset instrument_df in the prediction_service module to force reload
prediction_service.instrument_df = None
load_success = prediction_service.load_instrument_master()
print(f"prediction_service.load_instrument_master returned: {load_success}")

if load_success:
    if prediction_service.instrument_df is not None:
        print(f"DataFrame after load has {len(prediction_service.instrument_df)} rows and {len(prediction_service.instrument_df.columns)} columns.")
        print("First 5 rows of prediction_service.instrument_df:")
        print(prediction_service.instrument_df.head())
        print("\nColumns of prediction_service.instrument_df:")
        print(prediction_service.instrument_df.columns.tolist())
    else:
        print("WARNING: prediction_service.instrument_df is None even though load_instrument_master returned True.")
else:
    print("Failed to load instrument master from URL. Check network or URL validity.")

print("\n--- Testing get_supported_symbols directly ---")
try:
    symbols = prediction_service.get_supported_symbols()
    print(f"get_supported_symbols returned: {len(symbols)} symbols.")
    if symbols:
        print("First 5 supported symbols:")
        for s in symbols[:5]:
            print(s)
    else:
        print("No supported symbols found.")
except Exception as e:
    print(f"ERROR: Exception occurred when calling get_supported_symbols: {e}")
    import traceback
    traceback.print_exc()

print("\n--- Isolated testing complete ---")
