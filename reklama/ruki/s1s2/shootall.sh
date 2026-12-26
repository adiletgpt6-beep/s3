# shootall.sh OUTDIR : the pages of S1 and S2 in six languages, 4 at a time (S1 on :3101, S2 on :4173)
cd "$(dirname "$0")";for l in ky ru kk uz tr en;do for s in s2 s1;do echo $s $l;done;done|xargs -P 4 -L 1 sh -c 'rm -rf '$1'/scr_$0_$1;nice -n 3 node shoot.cjs $0 $1 '$1'/scr_$0_$1 >'$1'/shot_$0_$1.log 2>&1;echo $0 $1 $? >>'$1'/shots.txt'
