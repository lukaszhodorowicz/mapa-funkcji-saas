# Współtworzenie

Zgłoszenia błędów, pomysły i poprawki są mile widziane.

## Zgłaszanie błędu

Otwórz zgłoszenie w zakładce Issues i podaj:

- adres aplikacji SaaS, na której skill nie zadziałał;
- co zrobiłeś, czego oczekiwałeś i co się stało;
- system i wersję Pythona (`python3 --version`);
- końcówkę pliku `mapa-<nazwa>/dziennik.txt`, jeśli problem dotyczy mapy strony.

Problemy z bezpieczeństwem zgłaszasz według [SECURITY.md](SECURITY.md), nie publicznie.

## Poprawki

1. Przy większej zmianie najpierw otwórz zgłoszenie, żebyśmy uzgodnili kierunek.
2. Jedna zmiana na jedną prośbę o scalenie (pull request).
3. Skrypty zostają przy bibliotece standardowej Pythona i działają od Pythona 3.9.
4. Przed wysłaniem uruchom próbę:

```sh
sh tests/sprawdz.sh
```

Próba działa bez sieci: sprawdza składnię i pomoc każdego skryptu oraz składa raport z przykładowych danych w `tests/przyklad/`.
