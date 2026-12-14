# Co umie, a czego nie umie aplikacja z artefaktu

Stan na grudzień 2026. Źródła: dokumentacja Anthropic („What are artifacts”, „Install an artifact as an app”, dokumentacja artefaktów Claude Code). Gdy coś się zmieni, ufaj aktualnej dokumentacji, nie tej liście.

## Jak jest zbudowana

- Artefakt to jedna samodzielna strona, bez własnego serwera („one self-contained page with no backend”).
- Strona nie może sama łączyć się z cudzymi serwerami: zapytanie do zewnętrznego API albo obraz z cudzego serwera zostaje zablokowane. Połączenia z usługami idą przez konektory Claude („Connector calls go through claude.ai”).
- Biblioteki JavaScript można ładować tylko z kilku publicznych serwerów (m.in. cdnjs, unpkg, jsDelivr); resztę kodu Claude wkleja do środka strony.

## Dane

- Artefakt może zapisywać dane między uruchomieniami: zapis osobisty (każdy widzi tylko swoje) albo wspólny (wszyscy widzą to samo).
- Limit: do 100 MB i 25 000 zapisanych rekordów na artefakt.
- Zapis danych i podłączanie aplikacji (konektorów) są w planach Pro, Max, Ultra, Team i Enterprise; na planie Free ich nie ma. Na Free planuj przycisk „Eksportuj” i „Importuj”.

## Claude i konektory w aplikacji

- Aplikacja może prosić Claude o streszczenie, przepisanie, zaplanowanie itp. Każde takie zapytanie zużywa limit planu użytkownika.
- Usługi zewnętrzne (Gmail, Kalendarz Google, Slack, własne konektory MCP itd.) aplikacja używa przez konektory podłączone w Claude. Przy pierwszym użyciu Claude pyta o zgodę.
- Każdy, kto używa aplikacji, działa na swoim koncie Claude i swoich konektorach.

## Zgody po instalacji („Install as app”)

Aplikacja prosi o każdą z tych rzeczy osobno, a użytkownik odpowiada „Allow” albo „Don't allow”:

- powiadomienia,
- skróty klawiszowe działające w innych programach,
- okno na wierzchu innych okien,
- ikona w pasku menu (Mac) albo w zasobniku (Windows),
- pełny dostęp do komputera (uruchamianie programów, czytanie i zmienianie plików). Daj go tylko własnej aplikacji i tylko wtedy, gdy naprawdę jest potrzebny.

Zgoda dotyczy jednej wersji aplikacji; po każdej zmianie Claude pyta ponownie.

## Czego z SaaS nie przeniesiesz

- Pracy wielu osób na jednym serwerze z kontami, rolami i powiadomieniami e-mail do innych: nie ma serwera. Zostaje zapis wspólny artefaktu albo udostępnienie.
- Działania bez przerwy w tle: aplikacja działa, gdy jest uruchomiona i jest internet.
- Płatności, wysyłki SMS, dostępu do cudzych API bez konektora.
- Aplikacji na telefon: „Install as app” działa na komputerze (Mac, Windows, Linux w becie).
