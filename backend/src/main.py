import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv # Import load_dotenv
from src.models.user import db
from src.routes.user import user_bp
from src.routes.prediction import prediction_bp
from src.routes.dashboard import dashboard_bp # <-- Import the new blueprint
from src.routes.news import news_bp 
from src.routes.sector_growth import sector_growth_bp
from src.routes.watchlist import watchlist_bp
#from src.routes.upstox import upstox_bp
# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))

app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# --- START OF CORS FIX ---
# This will allow all origins to access your API endpoints starting with /api/.
# For development, this is perfectly fine.
# For production, you would restrict this to your actual frontend domain.
CORS(app, resources={r"/api/*": {"origins": "*"}})
# --- END OF CORS FIX ---

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(prediction_bp, url_prefix='/api/prediction')
app.register_blueprint(dashboard_bp) # Assuming this is at /api/dashboard based on prior steps
app.register_blueprint(news_bp)
app.register_blueprint(sector_growth_bp)
app.register_blueprint(watchlist_bp)
#
# app.register_blueprint(upstox_bp)
# uncomment if you need to use database
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
with app.app_context():
    db.create_all()

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    # Use environment variables for host and port, with defaults
    host = os.environ.get('FLASK_RUN_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_RUN_PORT', 5000))
    app.run(host=host, port=port, debug=True)
