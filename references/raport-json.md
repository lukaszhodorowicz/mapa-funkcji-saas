# Plik raport.json

Jedno źródło dla raportu HTML i dla `specyfikacja.md`. Oba pliki składa `bin/raport.py`, więc nie piszesz ich ręcznie.
Skrypt zatrzymuje się i wypisuje braki, gdy czegoś brakuje albo coś się nie zgadza.

Pisownia po polsku, prostymi zdaniami. Nazwy przycisków i ekranów aplikacji po polsku. Nazwa aplikacji jest własna, a nazwy produktu nie ma w prompcie.

```json
{
  "aplikacja": "Moje Zadania",
  "produkt": "Todoist",
  "adres": "https://todoist.com",
  "data": "2026-12-14",
  "po_co": "2-3 zdania: jaki problem rozwiązuje i dla kogo.",

  "konektory": [
    {"usluga": "Kalendarz Google", "nazwa": "Google Calendar",
     "adres": "https://claude.com/marketplace/connectors/google-calendar",
     "po_co": "Zadania z godziną trafiają do kalendarza.",
     "status": "podlaczony",
     "uwaga": ""}
  ],

  "funkcje": [
    {"obszar": "Zadania", "nazwa": "Szybkie dodawanie", "opis": "Jedno pole zamienia zdanie w zadanie.",
     "plan": "wszystkie", "zrodla": [3, 7], "wersja": "musi",
     "zachowanie": {"wejscie": "…", "dzieje_sie": "…", "pusto": "…", "blad": "…"}},
    {"obszar": "Współpraca", "nazwa": "Wspólne projekty", "opis": "…", "plan": "Pro",
     "zrodla": [12], "wersja": "poza", "powod": "Aplikacja z artefaktu nie ma serwera z kontami."}
  ],

  "ekrany": [
    {"nazwa": "Dziś", "po_co": "…", "uklad": "…",
     "elementy": ["przycisk „Dodaj zadanie”", "sekcja „Zaległe” z przyciskiem „Przełóż”"],
     "klikniecia": ["„Przełóż” → wybór daty dla wszystkich zaległych"],
     "pusto": "„Na dziś nic nie zostało.” i przycisk „Dodaj zadanie”",
     "przejscia": "z paska bocznego; do okna zadania",
     "wlasna_propozycja": false,
     "obraz": "obrazy/10.png"}
  ],

  "dane": [
    {"rzecz": "Zadanie", "gdzie": "zapis osobisty",
     "pola": ["nazwa", "projekt", "termin", "priorytet"],
     "przyklady": [
       {"nazwa": "Zamówić hydraulika", "projekt": "Remont łazienki", "termin": "jutro 9:00", "priorytet": "1"}
     ]}
  ],

  "zgody": ["powiadomienia"],
  "pelny_dostep": false,
  "wyglad": "2-3 zdania o własnym, prostym stylu; bez kolorów i logo oryginału.",
  "sprzecznosci": [{"opis": "Kalendarz: jedna strona mówi „wszystkie plany”, cennik „Pro”.", "zrodla": [5, 2]}],
  "prompt": "Zbuduj mi aplikację o nazwie „Moje Zadania”, …",
  "zrodla": [{"n": 1, "adres": "https://www.todoist.com/features", "pusta": false}]
}
```

## Zasady pól

- `wersja`: `musi` (pierwsza wersja, najwyżej 8 plus eksport i import), `pozniej` albo `poza`. Przy `pozniej` i `poza` pole `powod` jest obowiązkowe, przy `musi` pole `zachowanie` z czterema kluczami.
- `zrodla` w funkcji: numery z listy `zrodla` na końcu. Funkcja bez źródła tylko wtedy, gdy to Twój dodatek do pierwszej wersji (np. eksport i import).
- `status` konektora (sprawdzasz go w kroku 5 SKILL.md):
  - `podlaczony`: w tej sesji są narzędzia `mcp__claude_ai_<Nazwa>__…` inne niż `authenticate`;
  - `do-zalogowania`: są tylko narzędzia `authenticate` i `complete_authentication`;
  - `do-podlaczenia`: konektor jest w katalogu, a w sesji go nie ma;
  - `wlasny`: nie ma go w katalogu, ale producent ma serwer MCP (adres serwera wpisz w `uwaga`);
  - `brak-w-katalogu`: nie ma konektora, funkcja, która go potrzebuje, idzie do `poza`;
  - `opcjonalny`: konektor przyda się dopiero funkcjom z „pozniej”; pierwsza wersja go nie potrzebuje.
  Pusta lista `konektory` jest w porządku: raport napisze, że pierwsza wersja działa bez konektorów. `konektory.json` zbiera wyniki wszystkich uruchomień `konektory.py`; do raportu bierzesz tylko te usługi, których potrzebujesz.
- `ekrany`: pola `klikniecia`, `pusto`, `przejscia` są obowiązkowe, chyba że `wlasna_propozycja` = true. `true` dajesz tylko ekranowi, którego układu żadna strona nie opisuje; ekran opisany częściowo ma `false`, a dopowiedziane elementy mają w tekście dopisek „(własna propozycja)”. `obraz` to plik z `obrazy.json`, który pokazuje ten widok w oryginale (ten sam plik może stać przy kilku ekranach); gdy żaden nie pasuje, pomiń pole.
- `dane.przyklady`: 3-5 wierszy na rzecz. Bierz przykłady, które widać na stronach (szablony, zrzuty, przykłady w pomocy), przetłumaczone na polski; gdy stron brak, wymyśl je dla zwykłego użytkownika z Polski. Te przykłady trafiają też do promptu jako dane startowe aplikacji.
- `prompt`: kończy się zdaniem „Chcę ją potem zainstalować jako aplikację na komputerze (Install as app).” Konektory w prompcie nazywasz tak jak w katalogu (np. „przez konektor Google Calendar”).
