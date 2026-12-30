#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $# == 1 && $1 =~ ^(verify|gap|timer)$ ]] || { echo "bash run.bash verify|gap|timer" >&2; exit 2; }
mode=$1
out=$(mktemp -d "$PWD/.strom.XXXXXXXX")
echo "Output $out"
flags=(--edition 2021 -D warnings -O)
runtime=()
case "$(uname -s)" in
  MINGW*|MSYS*)
    ld="$(rustc --print sysroot)/lib/rustlib/x86_64-pc-windows-msvc/bin/rust-lld.exe"
    flags+=(--target x86_64-unknown-linux-musl -C "linker=$ld")
    runtime=(wsl.exe -d Ubuntu-24.04 --exec)
    ;;
  Linux) ;;
  *) echo "Linux or Git Bash + Ubuntu-24.04 WSL required" >&2; exit 2 ;;
esac
build() { rustc "${flags[@]}" "$@"; }
execute() { (cd "$out"; MSYS2_ARG_CONV_EXCL='*' "${runtime[@]}" "./$@"); }
rustc --version
if [[ $mode == verify ]]; then
    sha256sum -c SHA256SUMS
    (cd evidence; bash ../check-orders.bash)
    for prefix in gap timer; do
        pc="evidence/$prefix.pc"
        cmp -n "$(wc -c < "$pc")" "$pc" evidence/journal
        echo "$prefix PC journal prefix: $(wc -l < "$pc")"
    done
    build --test src/server.rs -o "$out/tests"
    build src/verify.rs -o "$out/verify"
    build lab/bilanz.rs -o "$out/bilanz"
    build lab/puls.rs -o "$out/puls"
    execute tests
    execute verify
    execute bilanz
else
    build src/server.rs -o "$out/server"
    execute server "$mode" | tee "$out/result.txt"
    cmp "$out/soll" "$out/reserve/bestand"
    cmp evidence/journal "$out/reserve/journal"
    (cd "$out/reserve"; bash ../../check-orders.bash)
fi
