import csv
import io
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


def policz_wskazniki(sciezka, kod_regionu=None, rok=None):
    """Oblicza podstawowe wskaźniki z opcjonalnym zawężeniem do regionu i roku."""
    dane = wczytaj_dane(sciezka)
    wiersze = [w for w in dane if isinstance(w, dict)]

    if kod_regionu:
        kod_szukany = str(kod_regionu).upper()
        wiersze = [
            w for w in wiersze if str(w.get("region") or w.get("Region", "")).upper() == kod_szukany
        ]
        etykieta_regionu = kod_szukany
    else:
        etykieta_regionu = "wszystkie"

    if rok is not None:
        rok_str = str(rok)
        wiersze = [
            w for w in wiersze if str(w.get("data") or w.get("Data", "")).startswith(rok_str)
        ]

    przychod = sum(float(w.get("przychod") or w.get("przychód") or w.get("Przychód", 0)) for w in wiersze)
    koszt = sum(float(w.get("koszt") or w.get("Koszt", 0)) for w in wiersze)
    liczba_zamowien = len(wiersze)
    marza = (przychod - koszt) / przychod if przychod > 0 else 0.0

    return {
        "region": etykieta_regionu,
        "przychod": przychod,
        "koszt": koszt,
        "liczba_zamowien": liczba_zamowien,
        "marza": marza,
    }


def zestawienie_regionow(sciezka="dane"):
    """Zwraca listę wskaźników dla każdego regionu w kolejności alfabetycznej kodów."""
    kody = dostepne_regiony(sciezka)
    return [policz_wskazniki(sciezka, kod) for kod in kody]


def wykaz_raportow():
    """Zwraca wszystkie zapisane raporty."""
    return list(_RAPORTY_PAMIEC)


def raporty_roku(rok, sciezka="dane"):
    """Zwraca listę zapisanych raportów dla danego roku."""
    return [r for r in _RAPORTY_PAMIEC if int(r.get("rok", 0)) == int(rok)]


def zapisz_raport(rok, region, uwagi=""):
    """Zapisuje raport dla danego roku i regionu wraz z uwagami."""
    raport = {"rok": int(rok), "region": str(region), "uwagi": uwagi or ""}
    _RAPORTY_PAMIEC.append(raport)
    return raport


def wczytaj_zbior(strumien):
    """Sprawdza zawartość strumienia CSV i zwraca liczbę wierszy danych."""
    surowe = strumien.read()
    tekst = surowe.decode("utf-8")
    czytnik = csv.DictReader(io.StringIO(tekst))
    naglowki = set(czytnik.fieldnames or [])
    wymagane = {"data", "koszt", "przychod", "region"}
    brakujace = sorted(wymagane - naglowki)
    if brakujace:
        raise ValueError(f"brak kolumn: {', '.join(brakujace)}")
    return sum(1 for _ in czytnik)