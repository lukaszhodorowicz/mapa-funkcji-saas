---
name: mapa-funkcji-saas
description: Z adresu dowolnej aplikacji SaaS robi mapę jej funkcji i specyfikację, z której Claude zbuduje własną aplikację na komputer (artefakt zainstalowany przez „Install as app” w Claude Desktop). Najpierw szuka mapy strony w popularnych miejscach (robots.txt, sitemap.xml, indeksy map), z niej wybiera strony, na których są opisane funkcje (funkcje, produkt, cennik, integracje, dokumentacja, pomoc, zmiany), czyta je, pobiera zrzuty produktu, sprawdza w katalogu konektorów Claude, co trzeba podłączyć, i składa czytelny raport HTML z menu (konektory, pierwsza wersja, ekrany, przykładowe dane, prompt z „Kopiuj”) oraz specyfikacja.md. Działa bez płatnych usług i kluczy: skrypty w samym Pythonie i wbudowany WebFetch. Use when ktoś mówi „zmapuj funkcje aplikacji X”, „jakie funkcje ma X”, „rozpisz funkcje tego SaaS”, „specyfikacja na podstawie strony X”, „chcę zbudować swoją wersję X”, „zrób mi aplikację jak X”, „zrób z tej strony specyfikację do zbudowania”.
---

# Mapa funkcji SaaS → specyfikacja własnej aplikacji

Użytkownik podaje adres aplikacji SaaS. Ty ustalasz, co ta aplikacja umie, i zapisujesz specyfikację, z której Claude zbuduje własną, prostszą aplikację na komputer.

## Zasady

1. **Funkcje, nie marka.** Nazwa nowej aplikacji jest własna. Nie kopiujesz logo, kolorów marki, grafik ani tekstów marketingowych. Specyfikacja opisuje własnymi słowami, co aplikacja robi.
2. **Każda funkcja ma źródło.** Do mapy trafia tylko to, co przeczytałeś na stronie, z adresem tej strony. Czego nie widziałeś, nie dopisujesz.
3. **Specyfikacja pod aplikację z artefaktu.** Zanim ją napiszesz, przeczytaj `references/ograniczenia-artefaktow.md`: bez własnego serwera, dane w zapisie artefaktu, usługi zewnętrzne tylko przez konektory Claude.
4. **Pierwsza wersja jest mała.** W specyfikacji najwyżej 8 funkcji „MUSI”. Reszta idzie do „Później” albo „Poza zakresem”, z powodem. Eksport i import danych (kopia na wypadek planu Free) dopisujesz zawsze i nie liczysz do tych 8.

Wszystkie pliki trafiają do jednego katalogu `mapa-<nazwa>/` w bieżącym folderze.

## Krok 0: podgląd na żywo

Zanim zaczniesz, otwórz stronę, która pokazuje pracę na bieżąco (etapy, liczniki, dziennik adresów, konektory, miniatury zrzutów):

```bash
python3 <katalog tego skilla>/bin/postep.py --katalog mapa-<nazwa> start --adres https://adres-aplikacji
```

Skrypty skilla same zgłaszają swoje kroki na tę stronę. Ty dopisujesz tylko czytanie stron (krok 3). Na końcu strona pokazuje „Raport gotowy” i przycisk do raportu. Pomiń ten krok tylko wtedy, gdy użytkownik nie chce podglądu.

## Krok 1: mapa strony

```bash
python3 <katalog tego skilla>/bin/mapa_strony.py https://adres-aplikacji --katalog mapa-<nazwa>
```

Skrypt szuka mapy strony po kolei: linie „Sitemap:” w `robots.txt`, `/sitemap.xml`, `/sitemap_index.xml`, `/wp-sitemap.xml` i inne popularne adresy, `<link rel="sitemap">` na stronie głównej, mapy subdomen `docs.`, `help.`, `support.`. Gdy mapy nie ma, bierze linki ze strony głównej. Odrzuca obce wersje językowe, blog, oferty pracy i strony prawne, a resztę ocenia po członach adresu. Zapisuje:

- `adresy.txt`: wszystkie adresy z mapy,
- `kandydaci.tsv`: adresy z oceną i rodzajem (funkcje, cennik, integracje, zmiany, dokumentacja, porównania, bezpieczeństwo, z menu),
- `wybrane.txt`: do 30 stron do przeczytania,
- `dziennik.txt`: co sprawdził i co znalazł.

**Brak Pythona** (zdarza się na Windows): zrób to samo narzędziem WebFetch. Pobierz `https://adres/robots.txt` i poszukaj linii „Sitemap:”. Potem pobierz `/sitemap.xml` i poproś o listę adresów ze słowami features, product, pricing, integrations, docs, help, changelog. Na koniec pobierz stronę główną i poproś o linki z menu. Ułóż z tego `wybrane.txt` ręcznie.

## Krok 2: przegląd wybranych stron

Przeczytaj `wybrane.txt` i przejrzyj początek `kandydaci.tsv`:

- usuń strony, które nic nie powiedzą o funkcjach (kontakt z działem sprzedaży, strona logowania, plik techniczny);
- dodaj z `kandydaci.tsv` ważne strony, których zabrakło, na przykład główną stronę funkcji albo spis dokumentacji;
- dodaj 3-5 stron pomocy, które opisują ekrany („getting started”, „widok listy”, „widok tablicy”, „ustawienia”): tylko z nich dowiesz się, jak wyglądają widoki, bo WebFetch czyta tekst, a nie zrzuty ekranu;
- zostaw najwyżej 30 stron i zapisz ostateczną listę z powrotem do `wybrane.txt` (nadpisz plik).

## Krok 3: czytanie stron

Na każdy adres z `wybrane.txt` wywołaj WebFetch z tym poleceniem:

```
Wypisz wszystkie funkcje produktu opisane na tej stronie. Dla każdej podaj: krótką nazwę funkcji, co robi (jedno zdanie), czy strona ogranicza ją do jakiegoś planu, oraz krótki fragment tekstu ze strony jako dowód. Osobno wypisz wszystko, co strona mówi o wyglądzie i obsłudze ekranów: nazwy widoków, gdzie co leży (pasek boczny, górny pasek, kolumny), nazwy przycisków i pól, co się dzieje po kliknięciu, jak wygląda pusty widok. Osobno wypisz przykładowe dane, które strona pokazuje (przykładowe zadania, projekty, klientów, kwoty), i usługi zewnętrzne, z którymi produkt się łączy. Pomiń hasła reklamowe bez konkretu, opinie klientów i stopkę. Jeśli strona nie ma treści (na przykład wymaga JavaScriptu), odpowiedz jednym słowem: PUSTA.
```

Wyniki dopisuj do `mapa-<nazwa>/notatki.md` w tym układzie:

```
## [3] https://adres-strony
Funkcje:
- <nazwa>: <co robi> (plan: <…> | brak) „<fragment>”
Ekrany:
- <widok>: <układ, przyciski, co po kliknięciu>
Przykłady danych:
- <rzecz>: <przykład>
Usługi zewnętrzne:
- <usługa>: <po co>
```

Po każdej przeczytanej stronie zgłoś ją na podgląd (jedno polecenie, liczba to funkcje z tej strony):

```bash
python3 <katalog tego skilla>/bin/postep.py --katalog mapa-<nazwa> dodaj --etap czytanie --tekst "przeczytane: /features · 12 funkcji" --licz funkcje=12 --adres-strony https://adres-strony
```

Numer w nawiasie to numer strony z listy „Strony przeczytane”, którą prowadzisz na końcu notatek. Gdy WebFetch napisze, że skrócił odpowiedź (długa strona, np. katalog integracji), zapytaj drugi raz o resztę, np. „wypisz pozycje od 31”. Strona PUSTA: zapisz to i poszukaj tej samej wiedzy w dokumentacji albo w centrum pomocy.

## Krok 4: mapa funkcji

Z notatek zrób `mapa-<nazwa>/mapa-funkcji.md`:

```
# Mapa funkcji: <nazwa produktu> (stan na <data>)

| Obszar | Funkcja | Co robi | Plan | Źródło |
| --- | --- | --- | --- | --- |
```

Obszar to grupa funkcji (np. zadania, kalendarz, współpraca, raporty, integracje). W kolumnie „Źródło” wpisujesz numery stron z listy, np. „[3], [7]”; pełne adresy stoją raz, w sekcji „Strony przeczytane” na końcu mapy. Ta sama funkcja z kilku stron to jeden wiersz. Gdy strony mówią co innego (np. różne plany dla tej samej funkcji), wpisz obie wersje ze źródłami w sekcji „Sprzeczności”. Na końcu sekcje „Strony przeczytane” i „Strony puste albo nieczytelne”.

## Krok 5: konektory

Ustal, z jakich usług zewnętrznych (kalendarz, poczta, płatności, dysk, komunikator) korzystają funkcje, które chcesz dać do pierwszej wersji. Potem:

1. Znajdź je w katalogu konektorów Claude:
   ```bash
   python3 <katalog tego skilla>/bin/konektory.py --katalog mapa-<nazwa> "google calendar" gmail stripe
   ```
   Skrypt bierze listę konektorów z publicznej mapy strony claude.com (ponad 1300 pozycji) i zapisuje dopasowania do `konektory.json`.
2. Sprawdź, które konektory użytkownik już ma: konektory z claude.ai widać w tej sesji jako narzędzia o nazwach `mcp__claude_ai_<Nazwa>__…` (np. `mcp__claude_ai_Google_Calendar__list_events`). Są narzędzia do pracy → konektor jest podłączony. Są tylko `authenticate` i `complete_authentication` → dodany, ale trzeba się zalogować. Nie ma żadnego → do podłączenia. Gdy w sesji nie ma żadnych narzędzi `mcp__claude_ai_`, napisz, że stanu nie dało się sprawdzić (np. Claude Code zalogowany kluczem API), i oznacz wszystkie jako do podłączenia.
3. Usługi bez konektora w katalogu: wyszukaj, czy producent ma zdalny serwer MCP (adres w dokumentacji producenta). Jest → status „wlasny” z adresem. Nie ma → funkcja idzie do „Poza zakresem”.

## Krok 6: zrzuty produktu

```bash
python3 <katalog tego skilla>/bin/obrazy.py --katalog mapa-<nazwa>
```

Skrypt pobiera ze stron z `wybrane.txt` do 12 obrazów z treści stron, które pokazują widoki aplikacji (banery podglądu strony pomija, chyba że dodasz `--podglad`) do `obrazy/` i zapisuje listę w `obrazy.json`. Obejrzyj je (Read na pliku obrazu) i przypisz do ekranów te, które pokazują dany widok. Obrazy służą tylko do raportu: nie wklejasz ich do budowanej aplikacji.

## Krok 7: raport i specyfikacja

Zapisz `mapa-<nazwa>/raport.json` dokładnie według `references/raport-json.md`, korzystając z notatek, mapy funkcji, konektorów i obrazów. Funkcje „MUSI” wybierz tak, żeby pierwsza wersja była użyteczna sama w sobie i dała się zbudować jako aplikacja z artefaktu. Funkcje, których aplikacja z artefaktu nie zrobi (np. praca zespołowa na wspólnym serwerze, wysyłka SMS bez konektora), wpisz do „poza” z powodem z `references/ograniczenia-artefaktow.md`. Prompt piszesz według sekcji „Prompt do zbudowania” z `references/wzor-specyfikacji.md`, z ekranami i przykładowymi danymi startowymi.

Potem złóż raport:

```bash
python3 <katalog tego skilla>/bin/raport.py --katalog mapa-<nazwa> --otworz
```

Skrypt sprawdza plik (funkcja MUSI bez zachowania, ekran bez opisu, źródło bez adresu, nazwa produktu w prompcie) i przy brakach kończy się listą do poprawy. Gdy przejdzie, zapisuje `raport.html` (menu u góry: Podsumowanie, Konektory, Pierwsza wersja, Ekrany, Dane, Zrzuty, Prompt, Mapa funkcji, Źródła) i `specyfikacja.md` i otwiera raport w przeglądarce (z podglądem na żywo raport otwiera przycisk „Raport gotowy” na stronie podglądu). Nie piszesz HTML ani specyfikacji ręcznie: poprawiasz `raport.json` i uruchamiasz skrypt ponownie.

## Krok 8: odpowiedź

W odpowiedzi podaj: ile stron przeczytałeś (i ile było pustych), ile funkcji jest w mapie, które weszły do pierwszej wersji, jakie konektory trzeba podłączyć przed budową (nazwa i status), ścieżkę `raport.html` i sam prompt w bloku kodu, gotowy do skopiowania.
