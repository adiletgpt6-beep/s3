# shootall.sh OUTDIR : the pages of the three sites in six languages, 4 at a time (S1 on :3101, S2 on :4173, S3 on :4351)
cd "$(dirname "$0")";for l in ky ru kk uz tr en;do for s in s2 s3 s1;do echo $s $l;done;done|xargs -P 4 -L 1 sh -c 'nice -n 5 node shoot.cjs $0 $1 '$1'/scr7_$0_$1 >'$1'/shot7_$0_$1.log 2>&1;echo $0 $1 $? >>'$1'/shots7.txt'
