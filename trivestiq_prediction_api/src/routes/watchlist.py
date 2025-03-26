# In a new file: src/routes/watchlist.py
from flask import Blueprint, request, jsonify
from src.prediction_service import get_watchlist_data

watchlist_bp = Blueprint('watchlist', __name__, url_prefix='/api/watchlist')

@watchlist_bp.route('/data', methods=['POST'])
def get_data():
    """
    Endpoint to get live data for a list of stocks in the watchlist.
    Expects a JSON payload with a "symbols" list.
    e.g., {"symbols": ["RELIANCE.NS", "TCS.NS"]}
    """
    try:
        payload = request.get_json()
        symbols = payload.get('symbols')

        if not symbols or not isinstance(symbols, list):
            return jsonify({'success': False, 'error': 'A list of symbols is required.'}), 400

        data = get_watchlist_data(symbols)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500