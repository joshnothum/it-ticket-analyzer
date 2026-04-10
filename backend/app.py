"""
app.py — Flask application entry point for the Accuracount IT Ticket Analyzer.

Registers all route blueprints and starts the development server.
All Gemini API calls stay on this side — never exposed to the frontend.
"""

import logging
from flask import Flask, jsonify
from flask_cors import CORS

from backend.config import Config
from backend.routes.ticket_routes import ticket_blueprint
from backend.routes.generate_routes import generate_blueprint

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """
    Application factory — construct and configure the Flask app.

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)

    # Allow the Vite dev server (port 5173) to call the API during development
    CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"])

    app.register_blueprint(ticket_blueprint)
    app.register_blueprint(generate_blueprint)

    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Health probe — confirms the API is reachable."""
        return jsonify({"status": "ok", "service": "accuracount-ticket-analyzer"}), 200

    return app


if __name__ == "__main__":
    flask_app = create_app()
    logger.info("Starting Accuracount API on port %d", Config.FLASK_PORT)
    flask_app.run(
        host="0.0.0.0",
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG,
    )
