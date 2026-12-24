#!/bin/bash
# steadyall.sh in out workers "f0 f1 [variant]" ... : the quieting pass, `workers` pieces at a time
AD="$(cd "$(dirname "$0")/.." && pwd)"; export AD; cd "$AD"; i=$1; o=$2; n=$3; shift 3; mkdir -p $o
printf '%s\n' "$@" | xargs -P $n -I{} sh -c 'set -- {}; nice -n 3 ${PY:-python3} k/steady.py '"$i $o"' $1 $2 $3 > log/'$(basename $o)'-steady-$1$3.txt 2>&1'
