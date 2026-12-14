#!/usr/bin/env python3
"""Składa z <katalog>/raport.json czytelny raport HTML (menu u góry, konektory, ekrany, dane, prompt z „Kopiuj”)
oraz specyfikacja.md, z której Claude buduje aplikację.

Użycie:
  python3 raport.py --katalog mapa-todoist [--otworz]
Układ pliku raport.json: references/raport-json.md. Gdy plik ma braki (np. funkcja MUSI bez zachowania,
źródło bez adresu, nazwa produktu w prompcie), skrypt wypisuje je i kończy się kodem 2 bez zapisywania.
Tylko biblioteka standardowa Pythona.
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys
import webbrowser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import postep  # noqa: E402

STATUSY = {
    "podlaczony": ("Podłączony", "ok"),
    "do-zalogowania": ("Dodany, zaloguj się", "uwaga"),
    "do-podlaczenia": ("Podłącz przed budową", "uwaga"),
    "wlasny": ("Własny konektor (adres serwera)", "uwaga"),
    "brak-w-katalogu": ("Brak konektora", "brak"),
    "opcjonalny": ("Opcjonalny, na później", "prop"),
}
NIE_DO_ZROBIENIA = ("podlaczony", "opcjonalny")
WERSJE = {"musi": "Pierwsza wersja", "pozniej": "Później", "poza": "Poza zakresem"}
ZNAK_MUSI = '<span class="pill musi">pierwsza wersja</span>'
e = html.escape


def bledy(d: dict, kat: pathlib.Path) -> list[str]:
    b = []
    for k in ("aplikacja", "produkt", "adres", "data", "po_co", "funkcje", "ekrany", "dane", "prompt", "zrodla", "konektory"):
        if k not in d:
            b.append(f"brak pola „{k}”")
    if b:
        return b
    numery = {z.get("n") for z in d["zrodla"]}
    musi = [f for f in d["funkcje"] if f.get("wersja") == "musi"]
    if not 1 <= len(musi) <= 9:
        b.append(f"funkcji „musi” jest {len(musi)}, ma być od 1 do 8 (plus eksport i import)")
    for f in d["funkcje"]:
        if f.get("wersja") not in WERSJE:
            b.append(f"funkcja „{f.get('nazwa')}”: wersja ma być musi, pozniej albo poza")
        if not f.get("zrodla") and f.get("wersja") != "musi":
            b.append(f"funkcja „{f.get('nazwa')}” nie ma źródła")
        if any(n not in numery for n in f.get("zrodla", [])):
            b.append(f"funkcja „{f.get('nazwa')}” odsyła do źródła, którego nie ma na liście")
        if f.get("wersja") == "musi" and not all((f.get("zachowanie") or {}).get(k) for k in ("wejscie", "dzieje_sie", "pusto", "blad")):
            b.append(f"funkcja MUSI „{f.get('nazwa')}” nie ma pełnego zachowania (wejscie, dzieje_sie, pusto, blad)")
        if f.get("wersja") in ("pozniej", "poza") and not f.get("powod"):
            b.append(f"funkcja „{f.get('nazwa')}” ({f.get('wersja')}) nie ma powodu")
    for s in d["ekrany"]:
        brak = [k for k in ("po_co", "uklad", "elementy") if not s.get(k)]
        if not s.get("wlasna_propozycja"):
            brak += [k for k in ("klikniecia", "pusto", "przejscia") if not s.get(k)]
        if brak:
            b.append(f"ekran „{s.get('nazwa')}” nie ma: {', '.join(brak)}")
        if s.get("obraz") and not (kat / s["obraz"]).exists():
            b.append(f"ekran „{s.get('nazwa')}”: nie ma pliku {s['obraz']}")
    for k in d["konektory"]:
        if k.get("status") not in STATUSY:
            b.append(f"konektor „{k.get('usluga')}”: status ma być jednym z {', '.join(STATUSY)}")
    produkt = d["produkt"].strip().lower()
    if produkt and re.search(rf"\b{re.escape(produkt)}\b", d["prompt"].lower()):
        b.append(f"prompt zawiera nazwę produktu „{d['produkt']}”")
    if d["aplikacja"].strip().lower() == produkt:
        b.append("aplikacja ma tę samą nazwę co produkt")
    return b


CSS = """
:root{--granat:#0e1422;--limonka:#a3e635;--limonka-j:#ecfccb;--szary:#5b6474;--linia:#e3e7ee;--tlo:#f7f8fa;
--ok:#15803d;--ok-t:#dcfce7;--uwaga:#b45309;--uwaga-t:#fef3c7;--brak:#b91c1c;--brak-t:#fee2e2}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}
body{margin:0;font:16px/1.55 "Plus Jakarta Sans",-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--granat);background:var(--tlo)}
nav{position:sticky;top:0;z-index:9;background:var(--granat);display:flex;gap:4px;align-items:center;padding:10px 24px;overflow-x:auto}
nav b{color:var(--limonka);margin-right:14px;white-space:nowrap}nav a{color:#e5e7eb;text-decoration:none;padding:6px 10px;border-radius:6px;white-space:nowrap;font-size:14px}
nav a:hover{background:#1f2937;color:#fff}
main{max-width:1100px;margin:0 auto;padding:28px 24px 80px}
section{background:#fff;border:1px solid var(--linia);border-radius:14px;padding:24px 28px;margin:0 0 22px}
h1{font-size:34px;margin:0 0 6px}h2{font-size:22px;margin:0 0 16px;display:flex;gap:10px;align-items:center}
h2:before{content:"";width:6px;height:22px;background:var(--limonka);border-radius:3px}h3{margin:0 0 6px;font-size:17px}
.pod{color:var(--szary);margin:0 0 18px}.pod a{color:var(--szary)}
.liczby{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:18px}
.liczba{background:var(--tlo);border-radius:12px;padding:14px 16px}.liczba b{display:block;font-size:30px;line-height:1.1}.liczba span{color:var(--szary);font-size:14px}
.karty{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
.karta{border:1px solid var(--linia);border-radius:12px;padding:16px 18px;background:#fff}
.pill{display:inline-block;font-size:12px;font-weight:700;padding:3px 9px;border-radius:99px;white-space:nowrap}
.ok{background:var(--ok-t);color:var(--ok)}.uwaga{background:var(--uwaga-t);color:var(--uwaga)}.brak{background:var(--brak-t);color:var(--brak)}
.musi{background:var(--limonka-j);color:#3f6212}.prop{background:#eef2ff;color:#4338ca}
.kroki{background:var(--tlo);border-radius:10px;padding:12px 16px 12px 34px;margin:14px 0 0}
.kroki li{margin:3px 0}
.konektor h3{display:flex;justify-content:space-between;gap:10px;align-items:start}
.konektor p{margin:6px 0;color:var(--szary);font-size:15px}
a.przycisk{display:inline-block;margin-top:8px;font-size:14px;font-weight:700;color:var(--granat);background:var(--limonka);padding:6px 12px;border-radius:8px;text-decoration:none}
ol.musi-lista{list-style:none;padding:0;margin:0;counter-reset:m}
ol.musi-lista>li{counter-increment:m;border:1px solid var(--linia);border-radius:12px;margin:0 0 10px;padding:12px 16px 12px 58px;position:relative}
ol.musi-lista>li:before{content:counter(m);position:absolute;left:16px;top:12px;width:28px;height:28px;border-radius:50%;background:var(--limonka);font-weight:800;display:grid;place-items:center}
dl{display:grid;grid-template-columns:130px 1fr;gap:4px 14px;margin:10px 0 0;font-size:15px}dt{color:var(--szary)}dd{margin:0}
details{border-top:1px solid var(--linia);padding:10px 0}details summary{cursor:pointer;font-weight:700}
.ekran{display:grid;grid-template-columns:1fr;gap:16px;border:1px solid var(--linia);border-radius:12px;padding:18px;margin:0 0 14px}
.ekran.z-obrazem{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}
.ekran img,.galeria img{width:100%;border-radius:10px;border:1px solid var(--linia);background:var(--tlo)}
.ekran ul{margin:4px 0;padding-left:18px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--linia);vertical-align:top}
th{background:var(--tlo);font-weight:700}.tab{overflow-x:auto}
.galeria{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}.galeria figure{margin:0}
.galeria figcaption{font-size:13px;color:var(--szary);margin-top:4px}
.prompt{position:relative}.prompt pre{background:var(--granat);color:#e5e7eb;border-radius:12px;padding:20px;white-space:pre-wrap;font-size:14px;line-height:1.5;margin:0}
.kopiuj{position:absolute;top:10px;right:10px;border:0;background:var(--limonka);font-weight:800;border-radius:8px;padding:7px 14px;cursor:pointer}
input.szukaj{width:100%;padding:10px 12px;border:1px solid var(--linia);border-radius:10px;font:inherit;margin:0 0 12px}
.zrodla{font-size:14px;columns:2;padding-left:22px}.zrodla a{color:var(--granat);word-break:break-all}
@media(max-width:800px){.ekran.z-obrazem{grid-template-columns:1fr}.zrodla{columns:1}dl{grid-template-columns:1fr}}
"""

JS = """
document.querySelectorAll('.kopiuj').forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(document.getElementById(b.dataset.cel).innerText);
b.textContent='Skopiowane';setTimeout(()=>b.textContent='Kopiuj',1500)});
const s=document.querySelector('input.szukaj');if(s)s.oninput=()=>{const q=s.value.toLowerCase();
document.querySelectorAll('#tabela-funkcji tbody tr').forEach(r=>r.style.display=r.innerText.toLowerCase().includes(q)?'':'none')};
"""


def lista_html(x) -> str:
    if isinstance(x, list):
        return "<ul>" + "".join(f"<li>{e(str(i))}</li>" for i in x) + "</ul>"
    return e(str(x or ""))


def zrodla_html(nums, adresy) -> str:
    return " ".join(f'<a href="{e(adresy.get(n, "#"))}" target="_blank">[{n}]</a>' for n in nums)


def zbuduj_html(d: dict, obrazy: list) -> str:
    adresy = {z["n"]: z["adres"] for z in d["zrodla"]}
    musi = [f for f in d["funkcje"] if f["wersja"] == "musi"]
    do_zrobienia = [k for k in d["konektory"] if k["status"] not in NIE_DO_ZROBIENIA]
    cz = []
    cz.append(f"""<section id="podsumowanie"><h1>{e(d['aplikacja'])}</h1>
<p class="pod">Specyfikacja aplikacji na komputer na podstawie funkcji <a href="{e(d['adres'])}" target="_blank">{e(d['produkt'])}</a>, stan na {e(d['data'])}</p>
<p>{e(d['po_co'])}</p><div class="liczby">
<div class="liczba"><b>{len(d['funkcje'])}</b><span>funkcji w mapie</span></div>
<div class="liczba"><b>{len(musi)}</b><span>w pierwszej wersji</span></div>
<div class="liczba"><b>{len(d['ekrany'])}</b><span>ekranów</span></div>
<div class="liczba"><b>{len(do_zrobienia)}</b><span>konektorów do podłączenia</span></div></div></section>""")
    # konektory
    karty = []
    for k in d["konektory"]:
        etykieta, klasa = STATUSY[k["status"]]
        link = f'<a class="przycisk" href="{e(k["adres"])}" target="_blank">Strona konektora</a>' if k.get("adres") else ""
        karty.append(f"""<div class="karta konektor"><h3>{e(k.get('nazwa') or k['usluga'])}<span class="pill {klasa}">{etykieta}</span></h3>
<p><b>Po co:</b> {e(k.get('po_co', ''))}</p>{f"<p>{e(k['uwaga'])}</p>" if k.get('uwaga') else ""}{link}</div>""")
    if not karty:
        karty.append('<div class="karta"><h3>Żadnego</h3><p>Pierwsza wersja działa bez konektorów.</p></div>')
    kroki = """<ol class="kroki"><li>Otwórz <a href="https://claude.ai/customize/connectors" target="_blank">katalog konektorów w claude.ai</a>.</li>
<li>Znajdź konektor i kliknij <b>Connect</b>, <b>Connect to Claude</b> albo <b>Add</b> (to, co pokazuje strona).</li>
<li>Zaloguj się do usługi i zgódź na dostęp.</li><li>Na planie Team i Enterprise konektor musi najpierw włączyć właściciel organizacji.</li></ol>"""
    cz.append(f'<section id="konektory"><h2>Konektory do podłączenia przed budową</h2><div class="karty">{"".join(karty)}</div>'
              + (kroki if do_zrobienia else "") + "</section>")
    # pierwsza wersja
    pozycje = []
    for f in musi:
        z = f["zachowanie"]
        pozycje.append(f"""<li><h3>{e(f['nazwa'])}</h3><div>{e(f['opis'])} {zrodla_html(f.get('zrodla', []), adresy)}</div>
<dl><dt>Wejście</dt><dd>{e(z['wejscie'])}</dd><dt>Co się dzieje</dt><dd>{e(z['dzieje_sie'])}</dd>
<dt>Pusto</dt><dd>{e(z['pusto'])}</dd><dt>Błąd</dt><dd>{e(z['blad'])}</dd></dl></li>""")
    reszta = ""
    for w in ("pozniej", "poza"):
        f_w = [f for f in d["funkcje"] if f["wersja"] == w]
        if f_w:
            reszta += (f"<details><summary>{WERSJE[w]} ({len(f_w)})</summary><ul>"
                       + "".join(f"<li><b>{e(f['nazwa'])}</b>: {e(f['powod'])}</li>" for f in f_w) + "</ul></details>")
    cz.append(f'<section id="wersja"><h2>Pierwsza wersja</h2><ol class="musi-lista">{"".join(pozycje)}</ol>{reszta}</section>')
    # ekrany
    ekrany = []
    for s in d["ekrany"]:
        obraz = f'<figure style="margin:0"><img src="{e(s["obraz"])}" alt="{e(s["nazwa"])}" loading="lazy"></figure>' if s.get("obraz") else ""
        prop = '<span class="pill prop">własna propozycja</span>' if s.get("wlasna_propozycja") else ""
        pola = [("Po co", s.get("po_co")), ("Układ", s.get("uklad")), ("Elementy", s.get("elementy")),
                ("Po kliknięciu", s.get("klikniecia")), ("Pusto", s.get("pusto")), ("Przejścia", s.get("przejscia"))]
        dl = "".join(f"<dt>{n}</dt><dd>{lista_html(v)}</dd>" for n, v in pola if v)
        ekrany.append(f'<div class="ekran{" z-obrazem" if obraz else ""}"><div><h3>{e(s["nazwa"])} {prop}</h3><dl>{dl}</dl></div>{obraz}</div>')
    cz.append(f'<section id="ekrany"><h2>Ekrany</h2>{"".join(ekrany)}</section>')
    # dane
    tabele = []
    for r in d["dane"]:
        przyklady = r.get("przyklady", [])
        pola = r.get("pola", [])
        wiersze = "".join("<tr>" + "".join(f"<td>{e(str(p.get(k, '')))}</td>" for k in pola) + "</tr>" for p in przyklady)
        tabele.append(f"""<h3>{e(r['rzecz'])} <span class="pill musi">{e(r.get('gdzie', 'zapis osobisty'))}</span></h3>
<div class="tab"><table><thead><tr>{"".join(f"<th>{e(k)}</th>" for k in pola)}</tr></thead><tbody>{wiersze}</tbody></table></div><br>""")
    cz.append(f'<section id="dane"><h2>Dane i przykłady</h2>{"".join(tabele)}</section>')
    # zrzuty
    if obrazy:
        cz.append('<section id="zrzuty"><h2>Jak to wygląda w oryginale</h2><p class="pod">Obrazy ze stron produktu, do podglądu układu. Nie kopiuj ich do swojej aplikacji.</p><div class="galeria">'
                  + "".join(f'<figure><a href="{e(o["plik"])}" target="_blank"><img src="{e(o["plik"])}" loading="lazy" alt="{e(o.get("opis", ""))}"></a>'
                            f'<figcaption>{e(o.get("opis", ""))} · <a href="{e(o["strona"])}" target="_blank">strona</a></figcaption></figure>' for o in obrazy)
                  + "</div></section>")
    # prompt
    cz.append(f"""<section id="prompt"><h2>Prompt do zbudowania</h2><p class="pod">Wklej w nowej rozmowie w Claude Desktop. Gdy artefakt działa: nazwa artefaktu w nagłówku → Install as app.</p>
<div class="prompt"><button class="kopiuj" data-cel="tekst-promptu">Kopiuj</button><pre id="tekst-promptu">{e(d['prompt'])}</pre></div></section>""")
    # mapa funkcji
    wiersze = "".join(f"<tr><td>{e(f.get('obszar', ''))}</td><td><b>{e(f['nazwa'])}</b></td><td>{e(f.get('opis', ''))}</td><td>{e(f.get('plan', ''))}</td>"
                      f"<td>{ZNAK_MUSI if f['wersja'] == 'musi' else e(WERSJE[f['wersja']])}</td>"
                      f"<td>{zrodla_html(f.get('zrodla', []), adresy)}</td></tr>"
                      for f in sorted(d["funkcje"], key=lambda f: (f.get("obszar", ""), f["nazwa"])))
    sprz = ""
    if d.get("sprzecznosci"):
        sprz = "<details><summary>Sprzeczności między stronami</summary><ul>" + "".join(
            f"<li>{e(s['opis'])} {zrodla_html(s.get('zrodla', []), adresy)}</li>" for s in d["sprzecznosci"]) + "</ul></details>"
    cz.append(f"""<section id="funkcje"><h2>Mapa funkcji</h2><input class="szukaj" placeholder="Szukaj funkcji…">
<div class="tab"><table id="tabela-funkcji"><thead><tr><th>Obszar</th><th>Funkcja</th><th>Co robi</th><th>Plan</th><th>Wersja</th><th>Źródło</th></tr></thead>
<tbody>{wiersze}</tbody></table></div>{sprz}</section>""")
    cz.append('<section id="zrodla"><h2>Źródła</h2><ol class="zrodla">' + "".join(
        f'<li value="{z["n"]}"><a href="{e(z["adres"])}" target="_blank">{e(z["adres"])}</a>{" (pusta)" if z.get("pusta") else ""}</li>'
        for z in d["zrodla"]) + "</ol></section>")
    menu = [("podsumowanie", "Podsumowanie"), ("konektory", "Konektory"), ("wersja", "Pierwsza wersja"), ("ekrany", "Ekrany"),
            ("dane", "Dane")] + ([("zrzuty", "Zrzuty")] if obrazy else []) + [("prompt", "Prompt"), ("funkcje", "Mapa funkcji"), ("zrodla", "Źródła")]
    return (f'<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{e(d['aplikacja'])}: specyfikacja</title>"
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap">'
            f"<style>{CSS}</style></head><body><nav><b>{e(d['aplikacja'])}</b>"
            + "".join(f'<a href="#{i}">{n}</a>' for i, n in menu) + f"</nav><main>{''.join(cz)}</main><script>{JS}</script></body></html>")


def zbuduj_md(d: dict) -> str:
    adresy = {z["n"]: z["adres"] for z in d["zrodla"]}
    w = [f"# Specyfikacja: {d['aplikacja']}", "", f"Na podstawie funkcji: {d['produkt']} ({d['adres']}), stan na {d['data']}.", "",
         "## Po co i dla kogo", d["po_co"], "", "## Pierwsza wersja", "### MUSI"]
    for i, f in enumerate([f for f in d["funkcje"] if f["wersja"] == "musi"], 1):
        z = f["zachowanie"]
        w += [f"{i}. **{f['nazwa']}**: {f['opis']}", f"   - Wejście: {z['wejscie']}", f"   - Co się dzieje: {z['dzieje_sie']}",
              f"   - Pusto: {z['pusto']}", f"   - Błąd: {z['blad']}"]
    for wer, tyt in (("pozniej", "Później"), ("poza", "Poza zakresem aplikacji z artefaktu")):
        w += ["", f"### {tyt}"] + [f"- {f['nazwa']}: {f['powod']}" for f in d["funkcje"] if f["wersja"] == wer]
    w += ["", "## Ekrany"]
    for s in d["ekrany"]:
        w += ["", f"### {s['nazwa']}" + (" (własna propozycja)" if s.get("wlasna_propozycja") else "")]
        for n, k in (("Po co", "po_co"), ("Układ", "uklad"), ("Elementy", "elementy"), ("Po kliknięciu", "klikniecia"),
                     ("Pusto", "pusto"), ("Przejścia", "przejscia")):
            v = s.get(k)
            if v:
                w.append(f"- {n}: " + ("; ".join(v) if isinstance(v, list) else v))
    w += ["", "## Dane"]
    for r in d["dane"]:
        w += ["", f"### {r['rzecz']} ({r.get('gdzie', 'zapis osobisty')})", "| " + " | ".join(r["pola"]) + " |",
              "|" + " --- |" * len(r["pola"])] + ["| " + " | ".join(str(p.get(k, "")) for k in r["pola"]) + " |" for p in r.get("przyklady", [])]
    w += ["", "## Konektory"] + [f"- {k.get('nazwa') or k['usluga']}: {k.get('po_co', '')} ({STATUSY[k['status']][0]})" for k in d["konektory"]]
    w += ["", "## Zgody aplikacji", "- " + (", ".join(d.get("zgody", [])) or "żadne"),
          f"- Pełny dostęp do komputera: {'tak' if d.get('pelny_dostep') else 'nie'}", "", "## Wygląd", d.get("wyglad", ""),
          "", "## Prompt do zbudowania", "```", d["prompt"], "```", "", "## Źródła"]
    w += [f"{z['n']}. {z['adres']}" + (" (pusta)" if z.get("pusta") else "") for z in d["zrodla"]]
    return "\n".join(w) + "\n"


def main() -> int:
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--katalog", type=pathlib.Path, required=True)
    ap.add_argument("--otworz", action="store_true", help="otwórz raport w przeglądarce")
    a = ap.parse_args()
    d = json.loads((a.katalog / "raport.json").read_text(encoding="utf-8"))
    postep.zapisz(a.katalog, "raport", f"sprawdzam raport.json: {len(d.get('funkcje', []))} funkcji, {len(d.get('ekrany', []))} ekranów",
                  ustaw={"funkcje": len(d.get("funkcje", []))})
    if b := bledy(d, a.katalog):
        postep.zapisz(a.katalog, "raport", f"braki w raport.json: {len(b)}, poprawiam", klasa="slaby")
        print("STOP: raport.json ma braki, popraw je i uruchom ponownie:\n  " + "\n  ".join(b), file=sys.stderr)
        return 2
    obrazy_plik = a.katalog / "obrazy.json"
    obrazy = json.loads(obrazy_plik.read_text(encoding="utf-8")) if obrazy_plik.exists() else []
    obrazy = [o for o in obrazy if (a.katalog / o["plik"]).exists()]
    (a.katalog / "raport.html").write_text(zbuduj_html(d, obrazy), encoding="utf-8")
    spec = a.katalog / "specyfikacja.md"
    nowa = zbuduj_md(d)
    if spec.exists() and spec.read_text(encoding="utf-8") != nowa:
        spec.with_suffix(".md.bak").write_text(spec.read_text(encoding="utf-8"), encoding="utf-8")
    spec.write_text(nowa, encoding="utf-8")
    print(f"Raport: {(a.katalog / 'raport.html').resolve()}\nSpecyfikacja: {(a.katalog / 'specyfikacja.md').resolve()}")
    postep.zapisz(a.katalog, "koniec", "Raport gotowy", raport="raport.html")
    if a.otworz and not (a.katalog / "postep.json").exists():   # z podglądem raport otwiera strona na żywo
        webbrowser.open((a.katalog / "raport.html").resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
