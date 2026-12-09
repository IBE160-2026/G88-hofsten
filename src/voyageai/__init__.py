"""VoyageAI local demonstration: one server-rendered Flask application."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask


def create_app() -> Flask:
    """Create the Flask app. Debug mode is left off (Flask's default).

    Flask is imported here, not at package level, so importing
    ``voyageai.domain`` or ``voyageai.application`` never loads Flask.
    """
    from flask import Flask

    from voyageai.presentation.routes import bp

    app = Flask(__name__)
    app.register_blueprint(bp)
    return app
