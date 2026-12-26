# all5.sh SITE LANG OUT : the whole film of one site and language with its cover
s=$1;L=$2;D=seg5_$s$L;mkdir -p $D;rm -f $D/*
for i in $(seq 0 23);do a=$((i*39));b=$((a+39));[ $b -gt 933 ]&&b=933;echo $(printf %02d $i) $a $b;done|SITE=$s L=$L D=$D xargs -P 4 -L 1 sh -c 'nice -n 3 ../ad/bl/bin/python s12/comp5.py $D/$0.mkv $1 $2 || echo BAD $0'
for f in $D/??.mkv;do echo "file '$PWD/$f'";done >$D/l.txt;../opt/v/ff9 -loglevel error -y -f concat -safe 0 -i $D/l.txt -c copy $D/v.mkv
bash s12/withcover.sh $D/v.mkv mix5$s$L.f32 cov/${s}_$L.jpg $3 && rm -rf $D; echo DONE $3
