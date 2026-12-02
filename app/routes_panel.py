from datetime import date
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from .decorators import rola_wymagana
from .forms import FiltrForm, RaportForm, ZbiorForm
from .services import (
    dostepne_regiony,
    policz_wskazniki,
    raport_dostepny,
    raporty_roku,
    wczytaj_zbior,
    wykaz_raportow,
    zapisz_raport,
    zestawienie_regionow,
)

panel_bp = Blueprint("panel", __name__)


@panel_bp.route("/")
def index():
    return render_template("index.html")


@panel_bp.route("/kpi")
@login_required
def kpi():
    regiony = dostepne_regiony()

    formularz = FiltrForm(request.args)
    formularz.region.choices = [("", "wszystkie")] + [(k, k) for k in regiony]

    region = None
    rok = None
    if formularz.validate():
        region = formularz.region.data or None
        rok = formularz.rok.data
    else:
        flash("Kryteria zawężenia zostały pominięte", "ostrzezenie")

    w = policz_wskazniki(region, rok)
    return render_template(
        "panel.html",
        formularz=formularz,
        wskazniki=w,
        zestawienie=zestawienie_regionow(),
        dzisiaj=date.today(),
    )


@panel_bp.route("/regiony/<kod>")
@login_required
def region(kod):
    if kod not in dostepne_regiony():
        abort(404, description=f"Nieznany region: {kod}")

    wskazniki = policz_wskazniki(kod)
    zestawienie = zestawienie_regionow()
    return render_template(
        "panel.html",
        wskazniki=wskazniki,
        zestawienie=zestawienie,
        dzisiaj=date.today(),
    )


@panel_bp.route("/raporty/nowy", methods=["GET", "POST"])
@rola_wymagana("analityk", "kierownik")
def nowy_raport():
    istniejace = {(r.rok, r.region) for r in wykaz_raportow()}
    formularz = RaportForm(istniejace=istniejace)
    formularz.region.choices = [(k, k) for k in dostepne_regiony()]

    if formularz.validate_on_submit():
        zapisany = zapisz_raport(
            formularz.rok.data,
            formularz.region.data,
            formularz.uwagi.data,
            formularz.szczegoly.data,
            autor_id=current_user.id,
        )
        if zapisany:
            flash(f"Raport za rok {formularz.rok.data} zapisany", "sukces")
            return redirect(url_for("panel.raport", rok=formularz.rok.data), code=303)
        formularz.rok.errors.append("Raport za ten rok i region już istnieje")

    status = 422 if formularz.errors else 200
    return render_template("new_report.html", formularz=formularz), status


@panel_bp.route("/raporty/<int:rok>")
@login_required
def raport(rok):
    zapisane = raporty_roku(rok)
    return render_template("report.html", rok=rok, zapisane=zapisane)


@panel_bp.get("/raporty/<int:id_raportu>/szczegoly")
@login_required
def szczegoly_raportu(id_raportu):
    raport_obj = raport_dostepny(id_raportu, current_user)
    if raport_obj is None:
        abort(404)
    return render_template("report_details.html", raport=raport_obj)


@panel_bp.route("/wczytaj", methods=["GET", "POST"])
@rola_wymagana("kierownik")
def wczytaj():
    formularz = ZbiorForm()
    if formularz.validate_on_submit():
        plik = formularz.plik.data
        nazwa = secure_filename(plik.filename)
        try:
            liczba = wczytaj_zbior(plik.stream)
        except ValueError as blad:
            formularz.plik.errors.append(f"Niepoprawna zawartość: {blad}")
        else:
            flash(f"Wczytano {liczba} zamówień z pliku {nazwa}", "sukces")
            return redirect(url_for("panel.wczytaj"), code=303)

    status = 422 if formularz.errors else 200
    return render_template("upload.html", formularz=formularz), status