from datetime import date
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from .errors import rejestruj_bledy
from .filters import zarejestruj_filtry
from .routes_api import api_bp
from .routes_panel import panel_bp
from .services import dostepne_regiony

csrf = CSRFProtect()


def create_app(config_name="default"):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "tajny-klucz-rozwojowy"
    app.config["SCIEZKA_DANYCH"] = "dane"
    app.config["WTF_I18N_ENABLED"] = False
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

    zarejestruj_filtry(app)

    @app.context_processor
    def dane_wspolne():
        sciezka = app.config.get("SCIEZKA_DANYCH", "dane")
        return {
            "regiony": dostepne_regiony(sciezka),
            "rok_biezacy": date.today().year,
        }

    rejestruj_bledy(app)
    app.register_blueprint(panel_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    csrf.init_app(app)

    return app