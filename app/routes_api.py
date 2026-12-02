from flask import Blueprint, abort, current_app, jsonify, request
from .services import policz_wskazniki, raporty_roku

api_bp = Blueprint("api", __name__)


@api_bp.get("/kpi")
def kpi():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    kod = request.args.get("region", "PL")
    wskazniki = policz_wskazniki(sciezka, kod)
    return jsonify(wskazniki)


@api_bp.get("/raporty")
def raporty():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    rok = request.args.get("rok", type=int)
    if rok is None:
        abort(400, description="Brak parametru rok")
    raporty_list = raporty_roku(sciezka, rok)
    return jsonify(rok=rok, raporty=raporty_list)