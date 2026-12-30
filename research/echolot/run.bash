#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -f -- "$tmp"/{test.exe,lab.exe,lab.pdb,test.pdb,zeiten.csv,faelle.csv,fragen.csv}; rmdir "$tmp"' EXIT
rustc --edition 2021 -D warnings --test src/main.rs -o "$tmp/test.exe"
"$tmp/test.exe"
rustc --edition 2021 -D warnings -O src/main.rs -o "$tmp/lab.exe"
(cd "$tmp"; ./lab.exe > zeiten.csv 2> faelle.csv)
for name in zeiten faelle fragen; do
  diff -u "evidence/$name.csv" "$tmp/$name.csv"
  cat "$tmp/$name.csv"
done
echo 'HALVETH ECHOLOT · 3 Tabellen reproduziert'
