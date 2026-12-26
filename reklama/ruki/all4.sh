# all4.sh LANG MIX OUT : the light version with the order line
L=$1;D=seg4_$L;mkdir -p $D;rm -f $D/*.mkv
for i in $(seq 0 23);do a=$((i*39));b=$((a+39));[ $b -gt 933 ]&&b=933;echo $(printf %02d $i) $a $b;done|V=day L=$L D=$D xargs -P 4 -L 1 sh -c 'nice -n 3 ../ad/bl/bin/python comp4.py $D/$0.mkv $1 $2 || echo BAD $0'
for f in $D/??.mkv;do echo "file '$PWD/$f'";done >$D/l.txt
../opt/v/ff9 -loglevel error -y -f concat -safe 0 -i $D/l.txt -vf "scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" -c:v libx264 -preset fast -crf 18.5 -maxrate 14M -bufsize 21M -profile:v high -level 4.2 -g 60 -an $D/v.mp4
bash mux.sh $D/v.mp4 $2 $3; echo DONE
