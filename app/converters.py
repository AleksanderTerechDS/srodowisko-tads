import csv
import json
from pathlib import Path


def _wczytaj_csv(plik):
    wiersze = []
    with open(plik, "r", encoding="utf-8-sig") as f:
        probka = f.read(1024)
        f.seek(0)
        separator = ";" if probka.count(";") > probka.count(",") else ","
        czytnik = csv.DictReader(f, delimiter=separator)
        for wiersz in czytnik:
            if wiersz:
                wiersze.append(dict(wiersz))
    return wiersze


def wczytaj_dane(sciezka="dane"):
    """Wczytuje dane z pliku lub katalogu (CSV oraz JSON)."""
    p = Path(sciezka)

    if not p.exists():
        baza = Path(__file__).resolve().parent.parent
        if (baza / "dane").exists():
            p = baza / "dane"
        elif Path("dane").exists():
            p = Path("dane")
        else:
            return []

    dane = []
    if p.is_dir():
        for plik in sorted(p.glob("*.csv")):
            try:
                dane.extend(_wczytaj_csv(plik))
            except Exception:
                pass
        for plik in sorted(p.glob("*.json")):
            if plik.name == "raporty.json":
                continue
            try:
                with open(plik, "r", encoding="utf-8") as f:
                    zawartosc = json.load(f)
                    reg = plik.stem.upper()
                    if isinstance(zawartosc, list):
                        for item in zawartosc:
                            if isinstance(item, dict):
                                if "region" not in item and "Region" not in item:
                                    item["region"] = reg
                                dane.append(item)
                    elif isinstance(zawartosc, dict):
                        if "region" not in zawartosc and "Region" not in zawartosc:
                            zawartosc["region"] = reg
                        dane.append(zawartosc)
            except Exception:
                pass
    elif p.is_file():
        if p.suffix.lower() == ".csv":
            dane.extend(_wczytaj_csv(p))
        else:
            with open(p, "r", encoding="utf-8") as f:
                zawartosc = json.load(f)
                if isinstance(zawartosc, list):
                    dane = zawartosc
                elif isinstance(zawartosc, dict):
                    dane = [zawartosc]

    return dane