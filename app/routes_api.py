from decimal import Decimal
from flask import Blueprint, abort, jsonify, request
from flask_login import login_required
from .services import dostepne_regiony, policz_wskazniki, raporty_roku

api_bp = Blueprint("api", __name__)


def _jako_liczby(slownik):
    return {k: float(v) if isinstance(v, Decimal) else v for k, v in slownik.items()}


@api_bp.get("/kpi")
@login_required
def kpi():
    kod = request.args.get("region", "PL")
    if kod.upper() not in dostepne_regiony():
        abort(404, description=f"Nieznany region: {kod}")
    wskazniki = policz_wskazniki(kod)
    return jsonify(_jako_liczby(wskazniki))


@api_bp.get("/raporty")
@api_bp.get("/v2/raporty")
@login_required
def raporty():
    rok = request.args.get("rok", type=int)
    if rok is None:
        abort(400, description="Brak parametru rok")
    raporty_list = raporty_roku(rok)
    return jsonify(rok=rok, raporty=raporty_list)