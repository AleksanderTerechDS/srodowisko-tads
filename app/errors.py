from flask import jsonify, render_template, request


def _odpowiedz_bledu(kod, szablon, domyslny_opis, blad):
    opis = getattr(blad, "description", None) or domyslny_opis
    if request.path.startswith("/api"):
        return jsonify(blad=opis, kod=kod), kod
    return render_template(szablon, opis=opis, kod=kod), kod


def rejestruj_bledy(app):
    @app.errorhandler(400)
    def bledne_zadanie(blad):
        return _odpowiedz_bledu(400, "errors/error.html", "Niepoprawne żądanie", blad)

    @app.errorhandler(403)
    def brak_uprawnien(blad):
        return _odpowiedz_bledu(403, "errors/403.html", "Brak uprawnień do tej operacji", blad)

    @app.errorhandler(404)
    def nie_znaleziono(blad):
        return _odpowiedz_bledu(404, "errors/error.html", "Nie znaleziono żądanej strony", blad)

    @app.errorhandler(413)
    def plik_za_duzy(blad):
        return _odpowiedz_bledu(413, "errors/error.html", "Przesłany plik jest za duży (limit 1 MiB)", blad)

    @app.errorhandler(500)
    def blad_serwera(blad):
        return _odpowiedz_bledu(500, "errors/error.html", "Wewnętrzny błąd serwera", blad)