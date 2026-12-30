#!/usr/bin/env bash
set -euo pipefail
declare -a v
for ((i=0;i<64;i++)); do v[i]=5000; done
n=0
sum=0
while read -r id art menge extra; do
    n=$((n+1))
    k=$(( (17*n+3)%64 ))
    q=$(( 1+(2*n)%5 ))
    [[ -z $extra && $id == "$n" && $art == "$k" && $menge == "$q" ]]
    v[k]=$((v[k]-q))
    sum=$((sum+q*990+q*25*k))
done <journal
[[ $n == 9600 ]]
printf '%s %s\n%s\n' "$n" "$sum" "${v[*]}" | cmp - bestand
echo "$n Buchungen | $sum Testcent | eindeutige IDs 1 bis $n"
