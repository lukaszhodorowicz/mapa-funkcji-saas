#!/usr/bin/env python3
"""Szuka mapy strony aplikacji SaaS i wybiera z niej strony, na których zwykle są opisane funkcje.

Użycie:
  python3 mapa_strony.py https://example.com [--katalog mapa-example] [--max-wybranych 30]
Kolejność szukania: robots.txt (linie „Sitemap:”), popularne adresy (/sitemap.xml, /sitemap_index.xml, /wp-sitemap.xml…),
<link rel="sitemap"> na stronie głównej, mapy subdomen docs./help./support., a gdy mapy nie ma: linki ze strony głównej.
Wynik w katalogu: adresy.txt (wszystkie adresy), kandydaci.tsv (ocena, rodzaj, adres), wybrane.txt (strony do przeczytania).
Tylko biblioteka standardowa Pythona: nic nie instaluje, nie wymaga kluczy ani płatnych usług.
"""
from __future__ import annotations

import argparse
import gzip
import html.parser
import pathlib
import re
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) mapa-funkcji-saas/1.0"
POPULARNE = ["/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml", "/sitemap.xml.gz", "/wp-sitemap.xml",
             "/sitemap/sitemap.xml", "/sitemaps/sitemap.xml", "/page-sitemap.xml", "/sitemap/index.xml"]
SUBDOMENY = ["docs", "help", "support", "developers"]
RODZAJE = [  # (rodzaj, waga, wzór całego członu ścieżki)
    ("funkcje", 10, r"features?(-.*)?|funkcje|funkcja|funktionen|fonctionnalites|products?|produkt|platform|capabilities|"
                    r"solutions?|use-?cases?|how-it-works|tour|overview|modules?|tools|ai"),
    ("cennik", 9, r"pricing|plans|cennik|preise|tarifs|precios|price"),
    ("integracje", 8, r"integrations?|integracje|connectors?|marketplace|app-?directory|extensions?|apps|api"),
    ("zmiany", 6, r"changelog|release-?notes|releases|whats-?new|updates|nowosci"),
    ("dokumentacja", 5, r"docs|documentation|help|support|guides?|knowledge(-base)?|kb|academy|learn|manual|faq|pomoc|getting-started"),
    ("porownania", 4, r"compare|comparison|vs|alternatives?|.+-vs-.+"),
    ("bezpieczenstwo", 3, r"security|bezpieczenstwo|trust"),
    ("szablony", 2, r"templates?|szablony"),
]
LIMITY = {"z menu": 8, "funkcje": 12, "cennik": 2, "integracje": 3, "dokumentacja": 10, "zmiany": 2, "porownania": 1,
          "bezpieczenstwo": 1, "szablony": 2}
EKRANY = re.compile(r"getting-started|introduc|overview|basics|guide|how-to|views?|board|list|calendar|dashboard|inbox|sidebar|navigat|interface|layout|settings|quick", re.I)
ODRZUC = re.compile(r"/(blog|news|careers?|jobs|press|legal|terms|privacy|cookies?|login|log-in|signin|sign-in|signup|sign-up|"
                    r"register|author|authors|tag|tags|category|categories|events?|webinars?|podcasts?|status|"
                    r"customers?|case-stud\w*|stories|partners?|affiliates?|careers|about|contact|brand|media|talk-to-sales|contact-sales|demo|book-a-demo)(/|$)|/page/\d", re.I)
KODY_JEZYKOW = ("en|pl|es|fr|de|pt|it|nl|ja|ko|zh|ru|sv|da|fi|nb|no|tr|id|th|vi|cs|sk|hu|ro|uk|he|ar|hi|ms|el|bg|hr|sl|"
                "lt|lv|et|sr|ca|tl|fil|bn|fa|ur")
JEZYK = re.compile(rf"^/((?:{KODY_JEZYKOW})(?:[-_][a-z0-9]{{2,4}})?)(?:/|$)", re.I)
OBCY_W_MAPIE = re.compile(rf"(?<![a-z])(?!en(?![a-z])|pl(?![a-z]))(?:{KODY_JEZYKOW})(?:[-_][a-z0-9]{{2,4}})?(?![a-z])", re.I)
SUFIKSY_2 = {"co", "com", "net", "org", "gov", "edu", "ac", "or", "ne", "go", "gob", "nom"}


class Przekierowania(urllib.request.HTTPRedirectHandler):
    """Python przed 3.11 nie idzie za przekierowaniem 308 (np. www.cal.com → cal.com); traktujemy je jak 307."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, 307 if code == 308 else code, msg, headers, newurl)

    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302


OTWIERACZ = urllib.request.build_opener(Przekierowania)
PODGLAD = {"kat": None}  # katalog z podglądem na żywo (postep.py start); None = bez podglądu


def zdarzenie(etap: str, tekst: str, **dane) -> None:
    if PODGLAD["kat"]:
        import postep  # noqa: PLC0415  (ten sam katalog)
        postep.zapisz(PODGLAD["kat"], etap, tekst, **dane)


def pobierz(url: str, log: list[str]) -> bytes | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
        with OTWIERACZ.open(req, timeout=20) as r:
            dane = r.read(30_000_000)
        if dane[:2] == b"\x1f\x8b":
            dane = gzip.decompress(dane)
        log.append(f"OK   {url}")
        return dane
    except Exception as e:  # noqa: BLE001  (sieć bywa różna, każdy błąd zapisujemy i idziemy dalej)
        log.append(f"BRAK {url} ({type(e).__name__}: {str(e)[:80]})")
        return None


class Linki(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.a, self.mapa = [], []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a" and d.get("href"):
            self.a.append(d["href"])
        if tag == "link" and "sitemap" in (d.get("rel") or "").lower() and d.get("href"):
            self.mapa.append(d["href"])


def domena_glowna(host: str) -> str:
    """www.cal.com → cal.com, app.example.co.uk → example.co.uk, example.com.pl → example.com.pl."""
    czesci = host.lower().split(".")
    if len(czesci) > 2 and len(czesci[-1]) == 2 and czesci[-2] in SUFIKSY_2:
        return ".".join(czesci[-3:])
    return ".".join(czesci[-2:])


def mapa_obcojezyczna(url: str) -> bool:
    """Mapa strony innej wersji językowej (np. /es/sitemap.xml, sitemap-de.xml): idzie na koniec kolejki."""
    return bool(OBCY_W_MAPIE.search(urllib.parse.urlsplit(url).path))


def nasz(url: str, dom: str) -> bool:
    h = urllib.parse.urlsplit(url).hostname or ""
    return h == dom or h.endswith("." + dom)


def zbierz(baza: str, log: list[str], max_map: int, max_adresow: int) -> tuple[list[str], list[str], list[str]]:
    """Zwraca (adresy stron, użyte mapy, linki ze strony głównej)."""
    host = urllib.parse.urlsplit(baza).hostname
    dom = domena_glowna(host)
    kolejka, obce, mapy, adresy, odwiedzone = [], [], [], [], set()
    zdarzenie("mapa", f"sprawdzam {baza}/robots.txt")
    robots = pobierz(baza + "/robots.txt", log)
    if robots:
        kolejka += re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots.decode("utf-8", "replace"))
    kolejka += [baza + s for s in POPULARNE]
    glowna = pobierz(baza + "/", log)
    linki = Linki()
    if glowna:
        linki.feed(glowna.decode("utf-8", "replace"))
        kolejka += [urllib.parse.urljoin(baza + "/", h) for h in linki.mapa]
    kolejka += [f"https://{s}.{dom}/sitemap.xml" for s in SUBDOMENY]
    while (kolejka or obce) and len(odwiedzone) < max_map and len(adresy) < max_adresow:
        if not kolejka:
            if adresy:   # mapy innych wersji językowych tylko wtedy, gdy nie ma żadnej innej
                break
            kolejka, obce = obce, []
        u = kolejka.pop(0)
        if u in odwiedzone or not nasz(u, dom):
            continue
        odwiedzone.add(u)
        tresc = pobierz(u, log)
        if not tresc or b"<loc" not in tresc:
            zdarzenie("mapa", f"brak: {urllib.parse.urlsplit(u).netloc}{urllib.parse.urlsplit(u).path}", klasa="slaby")
            continue
        loki = []
        for x in re.findall(rb"<loc>\s*(.*?)\s*</loc>", tresc, re.S):
            x = x.decode("utf-8", "replace").strip()
            if x.startswith("<![CDATA[") and x.endswith("]]>"):
                x = x[9:-3].strip()
            loki.append(html.unescape(x))
        if b"<sitemapindex" in tresc:
            mapy.append(u)
            zdarzenie("mapa", f"indeks map: {u} · {len(loki)} map", klasa="wazny")
            nowe = [x for x in loki if x not in odwiedzone]
            kolejka += [x for x in nowe if not mapa_obcojezyczna(x)]   # wszerz: najpierw mapy z robots.txt i subdomen
            obce += [x for x in nowe if mapa_obcojezyczna(x)]
        else:
            nasze = [x for x in loki if nasz(x, dom)]
            if nasze:
                mapy.append(u)
                adresy += nasze
                zdarzenie("mapa", f"mapa strony: {u} · {len(nasze)} adresów", licz={"adresy": len(nasze)}, adres=u)

    if not adresy and glowna:
        log.append("Mapy strony nie znalazłem: biorę linki ze strony głównej.")
        adresy = [urllib.parse.urljoin(baza + "/", h).split("#")[0] for h in linki.a]
        adresy = [a for a in adresy if a.startswith("http") and nasz(a, dom)]
    z_glownej = [urllib.parse.urljoin(baza + "/", h).split("#")[0].split("?")[0] for h in linki.a]
    z_glownej = [x for x in dict.fromkeys(z_glownej) if x.startswith("http") and nasz(x, dom)]
    return list(dict.fromkeys(adresy))[:max_adresow], mapy, z_glownej


def bez_obcych_jezykow(adresy: list[str]) -> list[str]:
    """Zostawia wersję bez prefiksu języka (albo /en/, /pl/), gdy taka istnieje w rozsądnej liczbie."""
    def jezyk(a):
        m = JEZYK.match(urllib.parse.urlsplit(a).path)
        return m.group(1).lower() if m else ""
    bez = [a for a in adresy if jezyk(a) in ("", "en", "en-us", "en_us", "pl")]
    return bez if len(bez) >= min(10, len(adresy)) else adresy


def ocen(adres: str) -> tuple[int, str]:
    """Rodzaj po całych członach ścieżki; pierwszy człon (albo subdomena docs./help.) waży najwięcej."""
    u = urllib.parse.urlsplit(adres)
    sciezka = (u.path or "/").lower()
    if ODRZUC.search(sciezka):
        return 0, ""
    czlony = [c for c in sciezka.split("/") if c]
    if czlony and JEZYK.match("/" + czlony[0]):
        czlony = czlony[1:]
    sub = (u.hostname or "").split(".")[0]
    for rodzaj, waga, wzor in RODZAJE:
        pasuje = re.compile(f"^(?:{wzor})$")
        if czlony and pasuje.match(czlony[0]) or (sub != "www" and pasuje.match(sub)):
            premia = 12 if rodzaj == "dokumentacja" and EKRANY.search(sciezka) else 0
            return max(1, waga * 10 - 3 * max(0, len(czlony) - 1) + premia), rodzaj
    for rodzaj, waga, wzor in RODZAJE:
        if any(re.match(f"^(?:{wzor})$", c) for c in czlony[1:]):
            return max(1, waga * 10 - 15 - 3 * max(0, len(czlony) - 1)), rodzaj
    return 0, ""


def klucz_strony(adres: str) -> tuple[str, str]:
    """(ta sama strona bez www i prefiksu języka, pierwszy człon ścieżki): do usuwania powtórek i limitu na sekcję."""
    u = urllib.parse.urlsplit(adres)
    czlony = [c for c in u.path.lower().split("/") if c]
    if czlony and JEZYK.match("/" + czlony[0]):
        czlony = czlony[1:]
    host = (u.hostname or "").removeprefix("www.")
    return host + "/" + "/".join(czlony), host + "/" + (czlony[0] if czlony else "")


def main() -> int:
    for strumien in (sys.stdout, sys.stderr):  # Windows z angielskim systemem pisze w cp1252 i wywraca się na „ł”
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adres", help="adres aplikacji, np. https://todoist.com")
    ap.add_argument("--katalog", type=pathlib.Path)
    ap.add_argument("--max-wybranych", type=int, default=30)
    ap.add_argument("--max-map", type=int, default=60)
    ap.add_argument("--max-adresow", type=int, default=50_000)
    a = ap.parse_args()
    baza = a.adres if "://" in a.adres else "https://" + a.adres
    u = urllib.parse.urlsplit(baza)
    baza = f"{u.scheme}://{u.netloc}"
    kat = a.katalog or pathlib.Path(f"mapa-{u.hostname.removeprefix('www.').split('.')[0]}")
    kat.mkdir(parents=True, exist_ok=True)
    log: list[str] = []
    if (kat / "postep.json").exists():
        PODGLAD["kat"] = kat
    adresy, mapy, z_glownej = zbierz(baza, log, a.max_map, a.max_adresow)
    adresy = bez_obcych_jezykow(adresy)
    menu = [x for x in bez_obcych_jezykow(z_glownej) if len([c for c in urllib.parse.urlsplit(x).path.split("/") if c]) == 1
            and not ODRZUC.search(urllib.parse.urlsplit(x).path.lower())]
    (kat / "adresy.txt").write_text("\n".join(adresy) + "\n", encoding="utf-8")
    ocenione = sorted(((s, r, x) for x in adresy for s, r in [ocen(x)] if s), key=lambda t: (-t[0], len(t[2])))
    znane = {x for _, _, x in ocenione}
    ocenione = [(75, "z menu", x) for x in menu if x not in znane] + ocenione
    (kat / "kandydaci.tsv").write_text("ocena\trodzaj\tadres\n" + "".join(f"{s}\t{r}\t{x}\n" for s, r, x in ocenione), encoding="utf-8")
    wybrane, ile, klucze, sekcje = [], {}, set(), {}
    for s, r, x in ocenione:
        klucz, sekcja = klucz_strony(x)
        limit_sekcji = 2 if sekcja.split("/")[-1].startswith("template") else {"funkcje": 6, "dokumentacja": 6}.get(r, 2)
        if klucz in klucze or sekcje.get((r, sekcja), 0) >= limit_sekcji:
            continue
        if ile.get(r, 0) < LIMITY[r] and len(wybrane) < a.max_wybranych:
            wybrane.append(f"{r}\t{x}")
            ile[r] = ile.get(r, 0) + 1
            klucze.add(klucz)
            sekcje[(r, sekcja)] = sekcje.get((r, sekcja), 0) + 1
    if not any(w.endswith(baza + "/") or w.endswith(baza) for w in wybrane):
        if len(wybrane) >= a.max_wybranych:
            wybrane.pop()
        wybrane.insert(0, f"glowna\t{baza}/")
    (kat / "wybrane.txt").write_text("\n".join(wybrane) + "\n", encoding="utf-8")
    zdarzenie("wybor", f"po odrzuceniu obcych języków zostaje {len(adresy):,} adresów".replace(",", " "), ustaw={"adresy": len(adresy)}, klasa="wazny")
    for w in wybrane:
        r, _, x = w.partition("\t")
        zdarzenie("wybor", f"[{r}] {urllib.parse.urlsplit(x).path or '/'}", licz={"strony": 1}, adres=x)
    (kat / "dziennik.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print(f"Mapy strony: {len(mapy)} ({', '.join(mapy[:3])}{'…' if len(mapy) > 3 else ''})")
    print(f"Adresy: {len(adresy)}, kandydaci: {len(ocenione)}, wybrane: {len(wybrane)}")
    print("Wybrane według rodzaju: " + ", ".join(f"{r} {n}" for r, n in ile.items()))
    print(f"Pliki: {kat}/adresy.txt, kandydaci.tsv, wybrane.txt, dziennik.txt")
    return 0 if adresy else 2


if __name__ == "__main__":
    sys.exit(main())
