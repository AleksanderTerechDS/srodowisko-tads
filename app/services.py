import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import io
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from .extensions import db
from .models import Raport, Zamowienie

WYMAGANE_KOLUMNY = {"data", "region", "przychod", "koszt"}


def wczytaj_zbior(strumien):
    """Wczytuje zamówienia z pliku CSV do bazy w jednej transakcji."""
    tekst = strumien.read().decode("utf-8")
    odczyt = csv.DictReader(io.StringIO(tekst))
    brak = WYMAGANE_KOLUMNY - set(odczyt.fieldnames or [])
    if brak:
        raise ValueError("brak kolumn: " + ", ".join(sorted(brak)))

    numer = 1
    try:
        for numer, w in enumerate(odczyt, start=2):
            db.session.add(
                Zamowienie(
                    data=date.fromisoformat(w["data"].strip()),
                    region=w["region"].strip().upper(),
                    przychod=Decimal(w["przychod"].strip()),
                    koszt=Decimal(w["koszt"].strip()),
                )
            )
        db.session.commit()
    except (ValueError, InvalidOperation) as blad:
        db.session.rollback()
        raise ValueError(f"wiersz {numer}: niepoprawna data lub liczba") from blad

    return numer - 1


def dostepne_regiony():
    """Zwraca posortowaną listę unikalnych kodów regionów z bazy."""
    zapytanie = db.select(Zamowienie.region).distinct().order_by(Zamowienie.region)
    return list(db.session.scalars(zapytanie).all())


def _zawez(zapytanie, region, rok):
    if region:
        zapytanie = zapytanie.where(Zamowienie.region == region.upper())
    if rok is not None:
        zapytanie = zapytanie.where(
            Zamowienie.data >= date(int(rok), 1, 1),
            Zamowienie.data < date(int(rok) + 1, 1, 1),
        )
    return zapytanie


def policz_wskazniki(region=None, rok=None):
    """Oblicza wskaźniki pojedynczym zapytaniem agregującym po stronie bazy."""
    zapytanie = _zawez(
        db.select(
            func.count().label("liczba_zamowien"),
            func.coalesce(func.sum(Zamowienie.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Zamowienie.koszt), 0).label("koszt"),
        ),
        region,
        rok,
    )
    wiersz = db.session.execute(zapytanie).one()
    przychod = Decimal(wiersz.przychod)
    koszt = Decimal(wiersz.koszt)
    marza = ((przychod - koszt) / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0")

    return {
        "region": region.upper() if region else "wszystkie",
        "liczba_zamowien": wiersz.liczba_zamowien,
        "przychod": przychod,
        "koszt": koszt,
        "marza": marza,
    }


def zestawienie_regionow():
    """Zwraca zestawienie dla wszystkich regionów jednym zapytaniem z GROUP BY."""
    zapytanie = (
        db.select(
            Zamowienie.region.label("region"),
            func.count().label("liczba_zamowien"),
            func.coalesce(func.sum(Zamowienie.przychod), 0).label("przychod"),
            func.coalesce(func.sum(Zamowienie.koszt), 0).label("koszt"),
        )
        .group_by(Zamowienie.region)
        .order_by(Zamowienie.region)
    )
    wyniki = []
    for w in db.session.execute(zapytanie).all():
        przychod = Decimal(w.przychod)
        koszt = Decimal(w.koszt)
        marza = ((przychod - koszt) / przychod).quantize(Decimal("0.0001")) if przychod > 0 else Decimal("0")
        wyniki.append(
            {
                "region": w.region,
                "liczba_zamowien": w.liczba_zamowien,
                "przychod": przychod,
                "koszt": koszt,
                "marza": marza,
            }
        )
    return wyniki


def zapisz_raport(rok, region, uwagi="", szczegoly=False, autor_id=None):
    """Zapisuje raport w bazie; przy naruszeniu UNIQUE wykonuje rollback i zwraca None."""
    raport = Raport(
        rok=int(rok),
        region=str(region).upper(),
        uwagi=uwagi or "",
        szczegoly=bool(szczegoly),
        autor_id=autor_id,
    )
    db.session.add(raport)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None
    return raport


def wykaz_raportow():
    """Zwraca wszystkie raporty posortowane od najnowszego roku i alfabetycznie po regionie."""
    zapytanie = db.select(Raport).order_by(Raport.rok.desc(), Raport.region.asc())
    return list(db.session.scalars(zapytanie).all())


def raporty_roku(rok):
    """Zwraca raporty z danego roku jako listę słowników."""
    zapytanie = db.select(Raport).where(Raport.rok == int(rok)).order_by(Raport.region.asc())
    raporty = db.session.scalars(zapytanie).all()
    return [{"rok": r.rok, "region": r.region, "uwagi": r.uwagi} for r in raporty]


def raport_dostepny(id_raportu, uzytkownik):
    """Zwraca raport o danym id, jeśli użytkownik jest kierownikiem lub jego autorem."""
    zapytanie = db.select(Raport).where(Raport.id == int(id_raportu))
    if not uzytkownik.ma_role("kierownik"):
        zapytanie = zapytanie.where(Raport.autor_id == uzytkownik.id)
    return db.session.scalar(zapytanie)