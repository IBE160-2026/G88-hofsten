"""VoyageAI local demonstration: one server-rendered Flask application."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask

    from voyageai.application.explanation import ExplanationPort

EXPLANATION_PORT_KEY = "voyageai.explanation_port"


def create_app(explanation_port: ExplanationPort | None = None) -> Flask:
    """Create the Flask app. Debug mode is left off (Flask's default).

    ``explanation_port`` is an optional live-explanation port (none by
    default; tests inject fakes). It is stored in
    ``app.extensions[EXPLANATION_PORT_KEY]`` for the dashboard route.

    Flask is imported here, not at package level, so importing
    ``voyageai.domain`` or ``voyageai.application`` never loads Flask.
    """
    from flask import Flask

    from voyageai.presentation.routes import bp

    app = Flask(__name__)
    app.extensions[EXPLANATION_PORT_KEY] = explanation_port
    app.register_blueprint(bp)
    return app
