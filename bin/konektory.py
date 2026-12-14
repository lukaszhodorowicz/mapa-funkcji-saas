#!/usr/bin/env python3
"""Szuka usług w publicznym katalogu konektorów Claude (claude.com/marketplace/connectors).

Użycie:
  python3 konektory.py --katalog mapa-todoist "google calendar" gmail stripe
Dla każdej usługi podaje do 3 pasujących konektorów: nazwę, opis i adres strony w katalogu.
Wynik dopisuje do <katalog>/konektory.json (usługa → kandydaci). Listę konektorów bierze z mapy strony
https://claude.com/sitemap.xml i trzyma w <katalog>/konektory-katalog.txt, żeby nie pobierać jej drugi raz.
Usługa bez dopasowania: BRAK, wtedy zostaje własny konektor (adres serwera MCP producenta) albo „Poza zakresem”.
Tylko biblioteka standardowa Pythona.
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mapa_strony import pobierz  # noqa: E402
import postep  # noqa: E402

MAPA = "https://claude.com/sitemap.xml"
STRONA = "https://claude.com/marketplace/connectors/"


def lista(kat: pathlib.Path, log: list[str]) -> list[str]:
    plik = kat / "konektory-katalog.txt"
    if plik.exists() and plik.stat().st_size > 100:
        return plik.read_text(encoding="utf-8").split()
    dane = pobierz(MAPA, log)
    slugi = sorted(set(re.findall(r"marketplace/connectors/([a-z0-9-]+)", (dane or b"").decode("utf-8", "replace"))))
    if slugi:
        plik.write_text("\n".join(slugi) + "\n", encoding="utf-8")
    return slugi


def dopasuj(usluga: str, slugi: list[str]) -> list[str]:
    u = re.sub(r"[^a-z0-9]+", "-", usluga.lower()).strip("-")
    bez = u.replace("-", "")
    oceny = []
    for s in slugi:
        sb = s.replace("-", "")
        if s == u:
            w = 0
        elif s.startswith(u + "-") or sb == bez:
            w = 1
        elif s.startswith(u) or sb.startswith(bez):
            w = 2
        elif u in s or bez in sb:
            w = 3
        else:
            continue
        oceny.append((w, len(s), s))
    return [s for _, _, s in sorted(oceny)[:3]]


def opis(slug: str, log: list[str]) -> dict:
    t = (pobierz(STRONA + slug, log) or b"").decode("utf-8", "replace")
    def meta(wzor):
        m = re.search(wzor, t, re.S)
        return html.unescape(m.group(1)).strip() if m else ""
    nazwa = re.sub(r"\s*connector\s*\|.*$", "", meta(r"<title>(.*?)</title>"), flags=re.I) or slug
    return {"slug": slug, "nazwa": nazwa, "opis": meta(r'<meta name="description" content="(.*?)"'), "adres": STRONA + slug}


def main() -> int:
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("uslugi", nargs="+", help="nazwy usług, np. gmail \"google calendar\" stripe")
    ap.add_argument("--katalog", type=pathlib.Path, default=pathlib.Path("."))
    a = ap.parse_args()
    a.katalog.mkdir(parents=True, exist_ok=True)
    log: list[str] = []
    slugi = lista(a.katalog, log)
    if not slugi:
        print("Nie udało się pobrać katalogu konektorów: " + "; ".join(log), file=sys.stderr)
        return 2
    wynik_plik = a.katalog / "konektory.json"
    wynik = json.loads(wynik_plik.read_text(encoding="utf-8")) if wynik_plik.exists() else {}
    print(f"Katalog konektorów Claude: {len(slugi)} pozycji")
    for usluga in a.uslugi:
        kandydaci = [opis(s, log) for s in dopasuj(usluga, slugi)]
        wynik[usluga] = kandydaci
        postep.zapisz(a.katalog, "konektory", f"szukam „{usluga}” wśród {len(slugi)} konektorów")
        if kandydaci:
            postep.zapisz(a.katalog, "konektory", f"konektor: {kandydaci[0]['nazwa']}", licz={"konektory": 1},
                          konektor=kandydaci[0]["nazwa"], klasa="wazny")
        else:
            postep.zapisz(a.katalog, "konektory", f"brak konektora: {usluga}", klasa="slaby")
        if not kandydaci:
            print(f"- {usluga}: BRAK w katalogu")
        for i, k in enumerate(kandydaci):
            print(f"{'-' if i == 0 else ' '} {usluga}: {k['nazwa']} | {k['opis'][:90]} | {k['adres']}")
    wynik_plik.write_text(json.dumps(wynik, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Zapisane: {wynik_plik}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
