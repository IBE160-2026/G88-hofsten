"""VoyageAI local demonstration: one server-rendered Flask application."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flask import Flask

    from voyageai.application.explanation import ExplanationPort

EXPLANATION_PORT_KEY = "voyageai.explanation_port"

# Default for ``create_app``: build the port from the process environment.
_FROM_ENVIRONMENT = object()


def create_app(explanation_port: ExplanationPort | None | object = _FROM_ENVIRONMENT) -> Flask:
    """Create the Flask app. Debug mode is left off (Flask's default).

    By default the optional live-explanation port is built from the process
    environment (``VOYAGEAI_AI_API_KEY``; none when the key is unset or
    blank). An explicit port, or ``None``, wins (tests inject fakes). The
    port is stored in ``app.extensions[EXPLANATION_PORT_KEY]`` for the
    dashboard route; the key itself is never put in ``app.config``.

    Flask and the adapter are imported here, not at package level, so
    importing ``voyageai.domain`` or ``voyageai.application`` never loads
    Flask; the provider SDK is imported only when a key is set.
    """
    import os

    from flask import Flask

    from voyageai.presentation.routes import bp

    if explanation_port is _FROM_ENVIRONMENT:
        from voyageai.adapters.anthropic_explainer import port_from_environment

        explanation_port = port_from_environment(os.environ)

    app = Flask(__name__)
    app.extensions[EXPLANATION_PORT_KEY] = explanation_port
    app.register_blueprint(bp)
    return app
