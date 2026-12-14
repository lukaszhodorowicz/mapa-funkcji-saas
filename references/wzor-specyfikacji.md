# Wzór specyfikacji

Plik `specyfikacja.md` składa `bin/raport.py` z `raport.json` (układ: `references/raport-json.md`); ręcznie go nie piszesz. Ten wzór pokazuje, co ma się w nim znaleźć, i opisuje prompt do zbudowania (sekcja „Prompt do zbudowania” niżej).

Specyfikację piszesz po polsku, prostymi zdaniami. Nazwy przycisków i ekranów w aplikacji też po polsku. Nie używasz nazwy oryginalnego produktu w nazwie aplikacji ani w prompcie.

```
# Specyfikacja: <własna nazwa aplikacji>

Na podstawie funkcji: <nazwa produktu> (<adres>), stan na <data>. Mapa funkcji: mapa-funkcji.md.

## Po co i dla kogo
<2-3 zdania: jaki problem rozwiązuje i kto z niej korzysta>

## Pierwsza wersja
### MUSI (najwyżej 8)
1. <funkcja>: <co robi, jedno zdanie>
### Później
- <funkcja>: <dlaczego nie teraz>
### Poza zakresem aplikacji z artefaktu
- <funkcja>: <powód z ograniczeń artefaktu>

## Ekrany
Każdy ekran opisany tak, żeby dało się go zbudować bez zgadywania. Opis bierzesz z notatek o ekranach; czego strony nie mówiły, oznaczasz „(własna propozycja)”.
Ekran, którego żadna przeczytana strona nie opisuje (np. ustawienia, eksport), dostaje tylko trzy pola: po co, układ, elementy, a pod nagłówkiem jedno zdanie „Cały ekran: własna propozycja.” zamiast znacznika przy każdym polu.
### <nazwa ekranu>
- Po co: <jedno zdanie>
- Układ: <np. lewy pasek z listą projektów, u góry pasek z wyszukiwarką i przyciskiem „Dodaj zadanie”, w środku lista zadań>
- Elementy: <każdy przycisk, pole, lista, przełącznik z nazwą po polsku i tym, co pokazuje>
- Po kliknięciu: <element → co się dzieje: otwiera okno, zmienia widok, zapisuje>
- Pusto: <co widać, gdy nie ma danych, np. „Brak zadań. Dodaj pierwsze.” i przycisk>
- Przejścia: <z którego ekranu się tu trafia i dokąd można przejść>

## Dane
| Rzecz | Pola | Gdzie zapisana |
| --- | --- | --- |
| <np. Zadanie> | <nazwa, termin, status…> | zapis osobisty artefaktu |

## Zachowanie funkcji „MUSI”
### <funkcja>
- Wejście: …
- Co się dzieje: …
- Pusto (brak danych): …
- Błąd: …

## Połączenia
- <usługa>: przez konektor <nazwa konektora w Claude>; bez konektora aplikacja działa dalej i mówi jednym zdaniem, czego brakuje.

## Zgody aplikacji
- <tylko potrzebne: powiadomienia / pasek menu / okno na wierzchu / skróty>; pełny dostęp do komputera: nie (albo: tak, bo …).

## Wygląd
<2-3 zdania: własny, prosty styl; czytelne napisy; bez kolorów i logo oryginału>

## Prompt do zbudowania
<blok kodu z promptem: „Zbuduj mi aplikację o nazwie <nazwa>, …”; punkty numerowane z funkcjami MUSI i ich zachowaniem; zapis danych osobisty; zgody tylko potrzebne; wszystkie napisy po polsku; „Nie ładuj skryptów z zewnętrznych stron.”; na końcu „Chcę ją potem zainstalować jako aplikację na komputerze (Install as app).”>

## Źródła
- <adres>: <co z niego wzięte>
```
