"""VoyageAI local demonstration: one server-rendered Flask application."""

from __future__ import annotations

from flask import Flask


def create_app() -> Flask:
    """Create the Flask app. Debug mode is left off (Flask's default)."""
    from voyageai.presentation.routes import bp

    app = Flask(__name__)
    app.register_blueprint(bp)
    return app
