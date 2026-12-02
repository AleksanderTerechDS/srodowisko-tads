from datetime import date
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from .services import policz_wskazniki, raporty_roku, zapisz_raport, zestawienie_regionow

panel_bp = Blueprint("panel", __name__)


@panel_bp.route("/")
@panel_bp.route("/kpi")
def kpi():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    kod = request.args.get("region", "PL")
    wskazniki = policz_wskazniki(sciezka, kod)
    zestawienie = zestawienie_regionow(sciezka)
    return render_template("panel.html", wskazniki=wskazniki, zestawienie=zestawienie, dzisiaj=date.today())


@panel_bp.route("/regiony/<kod>")
def region(kod):
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    wskazniki = policz_wskazniki(sciezka, kod)
    zestawienie = zestawienie_regionow(sciezka)
    return render_template("panel.html", wskazniki=wskazniki, zestawienie=zestawienie, dzisiaj=date.today())


@panel_bp.route("/raporty/nowy", methods=["POST"])
def nowy_raport():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    rok = request.form.get("rok", type=int)
    region_val = request.form.get("region", "PL")

    zapisz_raport(sciezka, rok, region_val)
    flash(f"Raport za rok {rok} został zapisany", "sukces")
    return redirect(url_for("panel.raport", rok=rok), code=303)


@panel_bp.route("/raporty/<int:rok>")
def raport(rok):
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    zapisane = raporty_roku(sciezka, rok)
    return render_template("report.html", rok=rok, zapisane=zapisane)