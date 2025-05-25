from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from src.prediction_service import predict_stock_prices, get_supported_symbols
import logging # Import logging here to use it in routes

# Configure logging for the routes blueprint
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')

prediction_bp = Blueprint('prediction', __name__)

@prediction_bp.route('/predict', methods=['POST'])
@cross_origin()
def predict_stock():
    """
    Endpoint to predict stock prices.
    
    Expected JSON payload:
    {
        "stock_symbol": "RELIANCE.NS",
        "days": 10
    }
    """
    logging.debug("Received request for /api/prediction/predict")
    try:
        data = request.get_json()
        
        if not data:
            logging.warning("No JSON data provided for prediction.")
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        stock_symbol = data.get('stock_symbol', '').strip()
        days = data.get('days', 10)
        
        if not stock_symbol:
            logging.warning("Missing 'stock_symbol' parameter for prediction.")
            return jsonify({
                'success': False,
                'error': 'stock_symbol is required'
            }), 400
        
        # Validate days parameter
        try:
            days = int(days)
            if days < 1 or days > 30:
                logging.warning(f"Invalid 'days' parameter value: {days}. Must be between 1 and 30.")
                return jsonify({
                    'success': False,
                    'error': 'days must be between 1 and 30'
                }), 400
        except (ValueError, TypeError):
            logging.warning(f"Invalid 'days' parameter type: {days}. Must be a valid integer.")
            return jsonify({
                'success': False,
                'error': 'days must be a valid integer'
            }), 400
        
        # Get predictions
        result = predict_stock_prices(stock_symbol, days)
        
        # Log the result from the service function
        logging.debug(f"predict_stock_prices returned: {result}")
        
        if result['success']:
            return jsonify(result), 200
        else:
            logging.error(f"Prediction failed for {stock_symbol}: {result.get('error', 'Unknown error from service')}")
            return jsonify(result), 500
            
    except Exception as e:
        logging.critical(f"CRITICAL ERROR in /predict endpoint handler: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@prediction_bp.route('/symbols', methods=['GET'])
@cross_origin()
def get_supported_symbols_route(): # Renamed to avoid recursion with the service function
    """
    Endpoint to get list of supported stock symbols.
    """
    logging.debug("Received request for /api/prediction/symbols")
    try:
        # Call the service function to get symbols
        symbols_result = get_supported_symbols() # This calls the function from src.prediction_service

        # Log the raw data returned by the service function
        logging.debug(f"get_supported_symbols service returned: {symbols_result}")

        # Check the structure of the result from the service function
        if isinstance(symbols_result, dict) and symbols_result.get("success") is not None:
            if symbols_result["success"]:
                return jsonify(symbols_result), 200 # Directly return the dict if success
            else:
                error_message = symbols_result.get("error", "Failed to retrieve symbols (service reported error).")
                logging.error(f"Error in /symbols endpoint: {error_message}")
                return jsonify({"success": False, "error": error_message}), 500
        else:
            # This path is for unexpected return types from the service function
            logging.critical(f"Service function get_supported_symbols returned unexpected type or structure: {type(symbols_result)} - {symbols_result}", exc_info=True)
            return jsonify({"success": False, "error": "Internal server error: Service returned an unexpected data format for symbols."}), 500

    except Exception as e:
        logging.critical(f"CRITICAL ERROR in /symbols endpoint handler: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@prediction_bp.route('/health', methods=['GET'])
@cross_origin()
def health_check():
    """
    Health check endpoint.
    """
    logging.debug("Received request for /api/prediction/health")
    return jsonify({
        'success': True,
        'message': 'Prediction API is running',
        'service': 'trivestiq_prediction_api'
    }), 200
