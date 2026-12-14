#!/usr/bin/env python3
"""Podgląd pracy skilla na żywo: strona w przeglądarce pokazuje etapy, liczniki, adresy i zrzuty.

Użycie:
  python3 postep.py --katalog mapa-todoist start --adres https://todoist.com   # kopiuje stronę i ją otwiera
  python3 postep.py --katalog mapa-todoist dodaj --etap czytanie --tekst "Przeczytane: /features" --licz funkcje=12
  python3 postep.py --katalog mapa-todoist koniec
Zdarzenia trafiają do <katalog>/postep.js (window.POSTEP = [...]). Strona na-zywo.html wczytuje ten plik co sekundę
przez znacznik <script>, więc działa wprost z dysku, bez serwera. Skrypty skilla wołają zapisz() same.
Etapy: mapa, wybor, czytanie, konektory, zrzuty, raport.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys
import time
import webbrowser

SZABLON = pathlib.Path(__file__).resolve().parent.parent / "szablon" / "na-zywo.html"


def _plik(kat: pathlib.Path) -> pathlib.Path:
    return pathlib.Path(kat) / "postep.json"


def zapisz(kat, etap: str, tekst: str, licz: dict | None = None, ustaw: dict | None = None, **dane) -> None:
    """Dopisuje zdarzenie. licz = przyrosty liczników (np. {"funkcje": 12}), ustaw = wartości liczników wprost."""
    try:
        kat = pathlib.Path(kat)
        if not _plik(kat).exists():
            return  # podgląd nie był uruchomiony: nic nie zapisujemy
        zdarzenia = json.loads(_plik(kat).read_text(encoding="utf-8"))
        z = {"t": round(time.time(), 2), "etap": etap, "tekst": tekst}
        if licz:
            z["licz"] = licz
        if ustaw:
            z["ustaw"] = ustaw
        z.update({k: v for k, v in dane.items() if v is not None})
        zdarzenia.append(z)
        tekst_json = json.dumps(zdarzenia, ensure_ascii=False)
        _plik(kat).write_text(tekst_json, encoding="utf-8")
        tymczasowy = kat / "postep.js.tmp"
        tymczasowy.write_text("window.POSTEP = " + tekst_json + ";", encoding="utf-8")
        tymczasowy.replace(kat / "postep.js")
    except Exception as blad:  # noqa: BLE001  (podgląd nigdy nie może zatrzymać właściwej pracy)
        print(f"(podgląd: {blad})", file=sys.stderr)


def main() -> int:
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--katalog", type=pathlib.Path, required=True)
    sub = ap.add_subparsers(dest="polecenie", required=True)
    s = sub.add_parser("start")
    s.add_argument("--adres", required=True)
    s.add_argument("--bez-otwierania", action="store_true")
    d = sub.add_parser("dodaj")
    d.add_argument("--etap", required=True)
    d.add_argument("--tekst", required=True)
    d.add_argument("--licz", action="append", default=[], help="licznik=przyrost, np. funkcje=12")
    d.add_argument("--adres-strony")
    sub.add_parser("koniec")
    a = ap.parse_args()
    a.katalog.mkdir(parents=True, exist_ok=True)
    if a.polecenie == "start":
        shutil.copy(SZABLON, a.katalog / "na-zywo.html")
        _plik(a.katalog).write_text("[]", encoding="utf-8")
        zapisz(a.katalog, "start", f"Analizuję {a.adres}", adres=a.adres)
        strona = (a.katalog / "na-zywo.html").resolve()
        print(f"Podgląd na żywo: {strona}")
        if not a.bez_otwierania:
            webbrowser.open(strona.as_uri())
    elif a.polecenie == "dodaj":
        licz = {}
        for para in a.licz:
            k, _, v = para.partition("=")
            licz[k.strip()] = int(v or 1)
        zapisz(a.katalog, a.etap, a.tekst, licz=licz or None, adres=a.adres_strony)
    else:
        zapisz(a.katalog, "koniec", "Raport gotowy", raport="raport.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
