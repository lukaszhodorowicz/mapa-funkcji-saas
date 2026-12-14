# Bezpieczeństwo

## Zgłaszanie podatności

Nie otwieraj publicznego zgłoszenia. Zgłoś problem prywatnie na GitHubie: **Security → Report a vulnerability** w tym repozytorium ([bezpośredni link](https://github.com/lukaszhodorowicz/mapa-funkcji-saas/security/advisories/new)).

Opisz, co da się zrobić, jak to powtórzyć i na której wersji. Odpowiedź dostaniesz w ciągu 7 dni.

## Wspierane wersje

Skill instalujesz z gałęzi `main`. Poprawki bezpieczeństwa trafiają tylko do najnowszej wersji na `main`, więc zaktualizuj skill przed zgłoszeniem (`git pull` w katalogu skilla).

## Co warto wiedzieć

- Skrypty pobierają publiczne strony z adresu, który podajesz, i zapisują wyniki tylko w katalogu `mapa-<nazwa>/`.
- Skill nie używa kluczy API ani haseł.
