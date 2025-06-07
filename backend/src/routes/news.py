# In src/routes/news.py
from flask import Blueprint, jsonify
from src.prediction_service import get_financial_news

news_bp = Blueprint('news', __name__, url_prefix='/api/news')

@news_bp.route('/', methods=['GET'])
def news_data():
    """ Endpoint to get the latest financial news. """
    try:
        articles = get_financial_news()
        if articles is not None:
            return jsonify({'success': True, 'articles': articles}), 200
        else:
            return jsonify({'success': False, 'error': 'Failed to fetch news articles.'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': f'An unexpected error occurred: {str(e)}'}), 500