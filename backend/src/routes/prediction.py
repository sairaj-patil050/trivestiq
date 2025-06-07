from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from src.prediction_service import predict_stock_prices, get_supported_symbols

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
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        stock_symbol = data.get('stock_symbol', '').strip()
        days = data.get('days', 10)
        
        if not stock_symbol:
            return jsonify({
                'success': False,
                'error': 'stock_symbol is required'
            }), 400
        
        # Validate days parameter
        try:
            days = int(days)
            if days < 1 or days > 30:
                return jsonify({
                    'success': False,
                    'error': 'days must be between 1 and 30'
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'days must be a valid integer'
            }), 400
        
        # Get predictions
        result = predict_stock_prices(stock_symbol, days)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@prediction_bp.route('/symbols', methods=['GET'])
@cross_origin()
def get_supported_symbols():
    """
    Endpoint to get list of supported stock symbols.
    """
    try:
        symbols = get_supported_symbols()
        return jsonify({
            'success': True,
            'symbols': symbols
        }), 200
    except Exception as e:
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
    return jsonify({
        'success': True,
        'message': 'Prediction API is running',
        'service': 'trivestiq_prediction_api'
    }), 200

