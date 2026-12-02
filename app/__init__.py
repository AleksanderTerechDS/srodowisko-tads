from datetime import date
import os
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from .auth import auth_bp
from .commands import zarejestruj_polecenia
from .errors import rejestruj_bledy
from .extensions import db, login_manager, migrate
from .filters import zarejestruj_filtry
from .routes_api import api_bp
from .routes_panel import panel_bp
from .services import dostepne_regiony

csrf = CSRFProtect()


def create_app(config_name="default"):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "tajny-klucz-rozwojowy")
    app.config["SCIEZKA_DANYCH"] = "dane/zamowienia.csv"
    app.config["WTF_I18N_ENABLED"] = False
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///panel.db")
    app.config["SQLALCHEMY_ECHO"] = False

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)

    zarejestruj_filtry(app)

    @app.context_processor
    def dane_wspolne():
        try:
            regiony = dostepne_regiony()
        except Exception:
            regiony = []
        return {
            "regiony": regiony,
            "rok_biezacy": date.today().year,
        }

    rejestruj_bledy(app)
    app.register_blueprint(panel_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    zarejestruj_polecenia(app)
    csrf.init_app(app)

    return app