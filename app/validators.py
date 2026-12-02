# app/services.py
import json
from pathlib import Path
from .converters import wczytaj_dane

_ZAPISANE_RAPORTY = []


def dostepne_regiony(sciezka):
    """Zwraca posortowaną listę unikalnych kodów regionów."""
    dane = wczytaj_dane(sciezka)
    regiony = set(w.get('region') for w in dane if 'region' in w)
    return sorted(list(regiony))


def policz_wskazniki(sciezka, kod_regionu):
    """Oblicza podstawowe wskaźniki dla wskazanego regionu."""
    dane = wczytaj_dane(sciezka)
    wiersze = [w for w in dane if w.get('region') == kod_regionu]

    if not wiersze:
        from werkzeug.exceptions import NotFound
        raise NotFound(f"Nieznany region: {kod_regionu}")

    przychod = sum(float(w.get('przychod', 0)) for w in wiersze)
    koszt = sum(float(w.get('koszt', 0)) for w in wiersze)
    liczba_zamowien = len(wiersze)
    marza = (przychod - koszt) / przychod if przychod > 0 else 0.0

    return {
        "region": kod_regionu,
        "przychod": przychod,
        "koszt": koszt,
        "liczba_zamowien": liczba_zamowien,
        "marza": marza
    }


def zestawienie_regionow(sciezka):
    """Zwraca listę wskaźników dla każdego regionu w kolejności alfabetycznej kodów."""
    kody = dostepne_regiony(sciezka)
    return [policz_wskazniki(sciezka, kod) for kod in kody]


def raporty_roku(sciezka, rok):
    """Zwraca listę zapisanych raportów dla danego roku."""
    return [item for item in _ZAPISANE_RAPORTY if item.get('rok') == int(rok)]


def zapisz_raport(sciezka, rok, region):
    """Zapisuje raport dla danego roku i regionu."""
    raport = {"rok": int(rok), "region": region}
    if raport not in _ZAPISANE_RAPORTY:
        _ZAPISANE_RAPORTY.append(raport)
    return raport