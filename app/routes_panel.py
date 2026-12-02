from datetime import date
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename
from .forms import FiltrForm, RaportForm, ZbiorForm
from .services import (
    dostepne_regiony,
    policz_wskazniki,
    raporty_roku,
    wczytaj_zbior,
    wykaz_raportow,
    zapisz_raport,
    zestawienie_regionow,
)

panel_bp = Blueprint("panel", __name__)


@panel_bp.route("/")
@panel_bp.route("/kpi")
def kpi():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    regiony = dostepne_regiony(sciezka)

    formularz = FiltrForm(request.args)
    formularz.region.choices = [("", "wszystkie")] + [(k, k) for k in regiony]

    region = None
    rok = None
    if formularz.validate():
        region = formularz.region.data or None
        rok = formularz.rok.data
    else:
        flash("Kryteria zawężenia zostały pominięte", "ostrzezenie")

    w = policz_wskazniki(sciezka, region, rok)
    return render_template(
        "panel.html",
        formularz=formularz,
        wskazniki=w,
        zestawienie=zestawienie_regionow(sciezka),
        dzisiaj=date.today(),
    )


@panel_bp.route("/regiony/<kod>")
def region(kod):
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    if kod not in dostepne_regiony(sciezka):
        abort(404, description=f"Nieznany region: {kod}")

    wskazniki = policz_wskazniki(sciezka, kod)
    zestawienie = zestawienie_regionow(sciezka)
    return render_template(
        "panel.html",
        wskazniki=wskazniki,
        zestawienie=zestawienie,
        dzisiaj=date.today(),
    )


@panel_bp.route("/raporty/nowy", methods=["GET", "POST"])
def nowy_raport():
    sciezka = current_app.config.get("SCIEZKA_DANYCH", "dane")
    regiony = dostepne_regiony(sciezka)

    istniejace = {(r["rok"], r["region"]) for r in wykaz_raportow()}
    formularz = RaportForm(istniejace=istniejace)
    formularz.region.choices = [(k, k) for k in regiony]

    if formularz.validate_on_submit():
        zapisz_raport(formularz.rok.data, formularz.region.data, formularz.uwagi.data)
        flash(f"Raport za rok {formularz.rok.data} zapisany", "sukces")
        return redirect(url_for("panel.raport", rok=formularz.rok.data), code=303)

    status = 422 if formularz.errors else 200
    return render_template("new_report.html", formularz=formularz), status


@panel_bp.route("/raporty/<int:rok>")
def raport(rok):
    zapisane = raporty_roku(rok)
    return render_template("report.html", rok=rok, zapisane=zapisane)


@panel_bp.route("/wczytaj", methods=["GET", "POST"])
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