from flask import Blueprint, jsonify
from src.prediction_service import get_dashboard_data

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@dashboard_bp.route('/data', methods=['GET'])
def dashboard_data():
    """
    Endpoint to get live data for the main dashboard.
    """
    try:
        data = get_dashboard_data()
        if data['success']:
            return jsonify(data), 200
        else:
            # Pass through the specific error from the service
            return jsonify(data), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An unexpected error occurred: {str(e)}'
        }), 500