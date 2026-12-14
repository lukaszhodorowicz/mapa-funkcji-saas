#!/bin/sh
# Próba bez sieci: składnia skryptów, pomoc każdego skryptu, raport z przykładowych danych i odmowa przy błędnych danych.
set -eu
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

"$PY" -m py_compile bin/*.py
for s in bin/*.py; do
  "$PY" "$s" --help > /dev/null
done

cp -r tests/przyklad "$TMP/mapa"
"$PY" bin/raport.py --katalog "$TMP/mapa"
test -s "$TMP/mapa/raport.html"
grep -q "Moja Lista" "$TMP/mapa/raport.html"
grep -q "## Prompt do zbudowania" "$TMP/mapa/specyfikacja.md"

sed 's/Zbuduj mi aplikację o nazwie/Zbuduj jak ExampleApp aplikację o nazwie/' tests/przyklad/raport.json > "$TMP/mapa/raport.json"
if "$PY" bin/raport.py --katalog "$TMP/mapa" 2> "$TMP/blad.txt"; then
  echo "raport.py przyjął prompt z nazwą produktu" >&2
  exit 1
fi
grep -q "prompt zawiera nazwę produktu" "$TMP/blad.txt"
echo "OK"
