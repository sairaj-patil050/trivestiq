from flask import Blueprint, jsonify
from src.services.upstox_service import fetch_portfolio_data

upstox_bp = Blueprint('upstox', __name__)

@upstox_bp.route('/api/upstox/portfolio', methods=['GET'])
def get_portfolio():
    data = fetch_portfolio_data()
    return jsonify(data)
