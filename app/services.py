import json
from pathlib import Path
from werkzeug.exceptions import NotFound
from .converters import wczytaj_dane

_RAPORTY_PAMIEC = []


def dostepne_regiony(sciezka="dane"):
    """Zwraca posortowaną listę unikalnych kodów regionów."""
    dane = wczytaj_dane(sciezka)
    regiony = set()
    for w in dane:
        if isinstance(w, dict):
            reg = w.get("region") or w.get("Region")
            if reg:
                regiony.add(str(reg).upper())
    return sorted(list(regiony))


def policz_wskazniki(sciezka, kod_regionu):
    """Oblicza podstawowe wskaźniki dla wskazanego regionu."""
    if not kod_regionu:
        raise NotFound("Nieznany region")

    dane = wczytaj_dane(sciezka)
    kod_szukany = str(kod_regionu).upper()
    wiersze = [
        w
        for w in dane
        if isinstance(w, dict) and str(w.get("region") or w.get("Region", "")).upper() == kod_szukany
    ]

    if not wiersze:
        raise NotFound(f"Nieznany region: {kod_regionu}")

    przychod = sum(float(w.get("przychod") or w.get("przychód") or w.get("Przychód", 0)) for w in wiersze)
    koszt = sum(float(w.get("koszt") or w.get("Koszt", 0)) for w in wiersze)
    liczba_zamowien = len(wiersze)
    marza = (przychod - koszt) / przychod if przychod > 0 else 0.0

    return {
        "region": kod_szukany,
        "przychod": przychod,
        "koszt": koszt,
        "liczba_zamowien": liczba_zamowien,
        "marza": marza,
    }


def zestawienie_regionow(sciezka="dane"):
    """Zwraca listę wskaźników dla każdego regionu w kolejności alfabetycznej kodów."""
    kody = dostepne_regiony(sciezka)
    return [policz_wskazniki(sciezka, kod) for kod in kody]


def raporty_roku(sciezka, rok):
    """Zwraca listę zapisanych raportów dla danego roku."""
    return [r for r in _RAPORTY_PAMIEC if int(r.get("rok", 0)) == int(rok)]


def zapisz_raport(sciezka, rok, region):
    """Zapisuje raport dla danego roku i regionu."""
    raport = {"rok": int(rok), "region": str(region)}
    if raport not in _RAPORTY_PAMIEC:
        _RAPORTY_PAMIEC.append(raport)
    return raport