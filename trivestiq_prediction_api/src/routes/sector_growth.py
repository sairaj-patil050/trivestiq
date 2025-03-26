# In a new file: src/routes/sector_growth.py

from flask import Blueprint, jsonify
from src.prediction_service import get_sector_growth_data

sector_growth_bp = Blueprint('sector_growth', __name__, url_prefix='/api/sector-growth')

@sector_growth_bp.route('/data', methods=['GET'])
def sector_growth_data():
    """Endpoint to get live sector performance data."""
    try:
        data = get_sector_growth_data()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500