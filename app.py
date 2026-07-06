"""
app.py
======
Application entry point.  Creates the Flask app, registers the
Blueprint from routes.py, and starts the development server.
"""

import logging
from flask import Flask
from config import Config

logging.basicConfig(
    level   = logging.INFO,
    format  = "%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # ── Core configuration ────────────────────────────────────
    app.config["SECRET_KEY"]     = Config.SECRET_KEY
    app.config["DEBUG"]          = Config.DEBUG
    app.config["SESSION_TYPE"]   = "filesystem"

    # ── Register Blueprint ────────────────────────────────────
    from routes import bp
    app.register_blueprint(bp)

    # ── Template context helpers ──────────────────────────────
    @app.context_processor
    def inject_globals():
        return {
            "app_name":        "Smart Home Energy Advisor",
            "currency":        Config.CURRENCY_SYMBOL,
            "tariff_rate":     Config.TARIFF_RATE,
            "watsonx_active":  Config.is_watsonx_configured(),
        }

    return app


# ─────────────────────────────────────────────────────────────
# Run directly:  python app.py
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    application = create_app()
    application.run(
        host  = Config.HOST,
        port  = Config.PORT,
        debug = Config.DEBUG,
    )
