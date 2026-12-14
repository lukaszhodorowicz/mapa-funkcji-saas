# mapa-funkcji-saas

Skill do Claude Code: z adresu aplikacji SaaS robi mapę jej funkcji i prompt, z którego zbudujesz własną aplikację.

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![CI](https://github.com/lukaszhodorowicz/mapa-funkcji-saas/actions/workflows/ci.yml/badge.svg)
![licencja](https://img.shields.io/github/license/lukaszhodorowicz/mapa-funkcji-saas?style=flat-square)

## Do czego to służy

Korzystasz z aplikacji internetowej na abonament (SaaS, na przykład Todoist), która prawie Ci pasuje, ale czegoś w niej brakuje albo płacisz za funkcje, których nie używasz. Podajesz skillowi adres jej strony. Skill zbiera ze strony opisy funkcji i składa raport z gotowym promptem. Prompt wklejasz w Claude Desktop, Claude buduje z niego artefakt (aplikację w oknie rozmowy), a artefakt instalujesz jako aplikację na komputerze (opcja „Install as app” w menu artefaktu).

## Co dostajesz

W folderze, w którym działa Claude Code, powstaje folder `mapa-<nazwa>/`, a w nim:

- `raport.html`: raport z menu (podsumowanie, konektory do podłączenia, pierwsza wersja aplikacji, ekrany, przykładowe dane, zrzuty oryginału, prompt z przyciskiem „Kopiuj”, mapa funkcji, źródła);
- `specyfikacja.md`: opis aplikacji do zbudowania (pierwsza wersja, ekrany, dane, konektory, prompt) w zwykłym pliku tekstowym;
- `mapa-funkcji.md`: tabela funkcji z obszarem, opisem, planem cenowym i stroną, z której pochodzi;
- `na-zywo.html`: podgląd pracy na żywo.

![Podgląd na żywo dla todoist.com po znalezieniu mapy strony i wybraniu stron](docs/podglad-na-zywo.png)

Podgląd na żywo dla todoist.com po znalezieniu mapy strony i wybraniu stron: 1648 adresów z mapy strony, 22 strony wybrane do przeczytania.

## Czego potrzebujesz

- Claude Code z wbudowanym narzędziem WebFetch.
- Python 3.9 lub nowszy. Nie musisz nic doinstalowywać ani zakładać kont i kluczy w płatnych usługach.
- Claude Desktop, żeby zbudować aplikację z promptu i ją zainstalować. Żeby aplikacja zapamiętywała dane i korzystała z konektorów, potrzebujesz płatnego planu Claude, szczegóły w [references/ograniczenia-artefaktow.md](references/ograniczenia-artefaktow.md).

## Jak zainstalować

macOS i Linux:

```bash
git clone https://github.com/lukaszhodorowicz/mapa-funkcji-saas.git ~/.claude/skills/mapa-funkcji-saas
```

Windows (PowerShell):

```powershell
git clone https://github.com/lukaszhodorowicz/mapa-funkcji-saas.git "$env:USERPROFILE\.claude\skills\mapa-funkcji-saas"
```

Potem uruchom Claude Code ponownie, żeby wczytał skill.

## Jak zacząć

W Claude Code napisz:

```
zmapuj funkcje aplikacji https://todoist.com
```

Skill zadziała też na „jakie funkcje ma …”, „chcę zbudować swoją wersję …” albo wywołany wprost: `/mapa-funkcji-saas https://todoist.com`.

Na koniec Claude podaje: ile stron przeczytał, ile funkcji jest w mapie, które weszły do pierwszej wersji, jakie konektory podłączyć przed budową, ścieżkę do `raport.html` i sam prompt do skopiowania.

## Jak to działa

1. **Mapa strony.** Skrypt szuka mapy strony, czyli spisu wszystkich podstron serwisu (`robots.txt`, `/sitemap.xml` i inne popularne adresy), także w częściach z dokumentacją i pomocą (`docs.`, `help.`, `support.`). Odrzuca blog, oferty pracy, strony prawne i obce wersje językowe. Wybiera do 30 stron z funkcjami, cennikiem, integracjami, dokumentacją i nowościami.
2. **Claude czyta strony.** Claude czyta wybrane strony narzędziem WebFetch i przy każdej funkcji zapisuje adres strony, z której ją wziął.
3. **Konektory.** Skrypt szuka potrzebnych usług (kalendarz, poczta, płatności) w publicznym katalogu konektorów Claude, a Claude sprawdza, które masz już podłączone.
4. **Zrzuty.** Skrypt pobiera do 12 obrazów z widokami aplikacji. Trafiają tylko do raportu, nie do Twojej aplikacji.
5. **Raport.** Skrypt sprawdza dane, na przykład czy każda funkcja ma źródło i czy w prompcie nie ma nazwy oryginału. Dopiero wtedy składa `raport.html` i `specyfikacja.md`.

Szczegóły każdego kroku: [SKILL.md](SKILL.md).

## Zasady, których skill pilnuje

- **Funkcje, nie marka.** Twoja aplikacja dostaje własną nazwę. Skill nie przenosi logo, kolorów, grafik ani tekstów reklamowych oryginału.
- **Każda funkcja ma źródło.** W mapie jest tylko to, co Claude przeczytał na stronie, razem z adresem tej strony.
- **Mała pierwsza wersja.** Najwyżej 8 funkcji „MUSI” plus eksport i import danych. Reszta trafia do „Później” albo „Poza zakresem”, z powodem.
- **Dopasowane do artefaktu.** Skill planuje aplikację tak, żeby działała bez własnego serwera i łączyła się z usługami zewnętrznymi przez konektory Claude.

## Czego skill nie zrobi

- Niektóre strony budują treść dopiero w przeglądarce i Claude widzi je jako puste. Skill zapisuje taką stronę jako pustą i szuka tych samych informacji w dokumentacji albo w centrum pomocy.
- Aplikacja z artefaktu nie zastąpi wszystkiego. Nie da kilku osobom wspólnego serwera z kontami i rolami. Działa tylko wtedy, gdy jest uruchomiona. Płatności i SMS-y obsłuży tylko przez konektor. Nie zainstalujesz jej na telefonie. Pełna lista: [references/ograniczenia-artefaktow.md](references/ograniczenia-artefaktow.md).

## Jak pomóc

Błędy i pomysły zgłaszaj w zakładce Issues u góry tej strony. Zasady: [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencja

MIT, zobacz [LICENSE](LICENSE).
