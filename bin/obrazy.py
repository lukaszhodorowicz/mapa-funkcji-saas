#!/usr/bin/env python3
"""Pobiera ze stron aplikacji obrazy, które pokazują produkt (zrzuty ekranu, widoki), do raportu.

Użycie:
  python3 obrazy.py --katalog mapa-todoist [--max 12] [--na-strone 2]
Czyta <katalog>/wybrane.txt i z każdej strony bierze obrazy <img>, których adres
albo opis wskazuje widok aplikacji (screenshot, app, dashboard, board, calendar…). Pomija logo, ikony,
awatary i grafiki SVG. Zapisuje pliki do <katalog>/obrazy/ i listę do <katalog>/obrazy.json
(plik, opis, strona). Obrazy służą do raportu i do zrozumienia widoków: nie wklejasz ich do budowanej aplikacji.
Tylko biblioteka standardowa Pythona.
"""
from __future__ import annotations

import argparse
import hashlib
import html.parser
import json
import pathlib
import re
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mapa_strony import pobierz  # noqa: E402
import postep  # noqa: E402

POMIN = re.compile(r"logo|icon|favicon|avatar|badge|sprite|pixel|tracking|emoji|flag|spinner|placeholder|author|headshot|"
                   r"portrait|testimonial|customer|partner|\.svg(\?|$)|data:image", re.I)
WIDOK = re.compile(r"screenshot|screen|app|product|dashboard|view|ui\b|interface|board|calendar|inbox|editor|list|"
                   r"task|project|feature|today|upcoming|preview|demo|hero|mockup", re.I)
TYPY = {b"\xff\xd8": ".jpg", b"\x89P": ".png", b"RI": ".webp", b"GI": ".gif"}


class Obrazki(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.og, self.img, self.tytul, self._t = "", [], "", False

    def handle_starttag(self, tag, attrs):
        d = {k: (v or "") for k, v in attrs}
        if tag == "meta" and d.get("property", d.get("name", "")).lower() in ("og:image", "twitter:image") and not self.og:
            self.og = d.get("content", "")
        if tag == "img":
            src = d.get("src") or d.get("data-src") or (d.get("srcset", "").split(",")[-1].strip().split(" ")[0])
            if src:
                self.img.append((src, d.get("alt", ""), d.get("width", "")))
        if tag == "title":
            self._t = True

    def handle_data(self, data):
        if self._t:
            self.tytul += data

    def handle_endtag(self, tag):
        if tag == "title":
            self._t = False


def main() -> int:
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--katalog", type=pathlib.Path, required=True)
    ap.add_argument("--max", type=int, default=12)
    ap.add_argument("--na-strone", type=int, default=2)
    ap.add_argument("--podglad", action="store_true",
                    help="bierz też obrazek podglądu strony (og:image); zwykle to baner reklamowy, nie widok aplikacji")
    a = ap.parse_args()
    strony = [l.split("\t")[-1].strip() for l in (a.katalog / "wybrane.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    kat_obr = a.katalog / "obrazy"
    kat_obr.mkdir(exist_ok=True)
    log: list[str] = []
    wynik, widziane, odciski = [], set(), set()
    postep.zapisz(a.katalog, "zrzuty", f"szukam widoków aplikacji na {len(strony)} stronach", klasa="wazny")
    for strona in strony:
        if len(wynik) >= a.max:
            break
        tresc = pobierz(strona, log)
        if not tresc:
            continue
        p = Obrazki()
        p.feed(tresc.decode("utf-8", "replace"))
        # najpierw obrazy z treści strony (zrzuty widoków), obrazek podglądu (og:image) tylko na końcu:
        # na stronach pomocy bywa ten sam baner na każdej stronie
        kandydaci = [(s, alt, w) for s, alt, w in p.img if not POMIN.search(s + " " + alt)
                     and (WIDOK.search(s + " " + alt)) and not (w.isdigit() and int(w) < 400)]
        if p.og and a.podglad:
            kandydaci.append((p.og, p.tytul.strip(), ""))
        z_tej = 0
        for src, alt, _ in kandydaci:
            url = urllib.parse.urljoin(strona, src.strip())
            if url in widziane or not url.startswith("http") or POMIN.search(url):
                continue
            widziane.add(url)
            dane = pobierz(url, log)
            if not dane or not 15_000 < len(dane) < 6_000_000 or dane[:2] not in TYPY:
                continue
            odcisk = hashlib.sha1(dane).hexdigest()
            if odcisk in odciski:   # ten sam obraz pod innym adresem (np. wspólny baner)
                continue
            odciski.add(odcisk)
            plik = kat_obr / f"{len(wynik) + 1:02d}{TYPY[dane[:2]]}"
            plik.write_bytes(dane)
            wynik.append({"plik": f"obrazy/{plik.name}", "opis": (alt or p.tytul).strip()[:160], "strona": strona,
                          "rodzaj": "podglad strony" if src == p.og else "obraz z tresci"})
            z_tej += 1
            postep.zapisz(a.katalog, "zrzuty", f"zrzut: {wynik[-1]['opis'][:70]}", licz={"zrzuty": 1}, obraz=wynik[-1]["plik"])
            if z_tej >= a.na_strone or len(wynik) >= a.max:
                break
    (a.katalog / "obrazy.json").write_text(json.dumps(wynik, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Obrazy: {len(wynik)} z {len(strony)} stron → {kat_obr}/, lista: {a.katalog / 'obrazy.json'}")
    for w in wynik:
        print(f"  {w['plik']}  {w['opis'][:70]}  ({w['strona']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
