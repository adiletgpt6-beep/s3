#!/bin/bash
# final.sh : the plates of the film, one shot after another (one process with all cores is the fastest); frames that exist are skipped. The last number: samples; after the quieting pass 2-3 are enough
AD="$(cd "$(dirname "$0")/.." && pwd)"; export AD; cd "$AD"; export OMP_NUM_THREADS=4; mkdir -p pl
for j in "A 0 134 3" "C 135 207 3 cyr" "D 208 279 3" "E 280 387 2" "F 388 496 2" "G 497 568 2" "H 569 640 2" "I 641 758 2" "C 135 207 2 lat"; do set -- $j; nice -n 5 ${PY:-python3} k/film.py $1 1080 1920 $4 $2 $3 1 $AD/pl $5 > log/pl-$1$5.txt 2>&1; done; echo ALL > log/pl-all.txt
