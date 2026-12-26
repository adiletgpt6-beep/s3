# film6.sh SITE LANG OUT.mp4 : the film without a cover. First the picture without words (kept in base/), then the phrase and the order line over it: a new phrase needs only the second half
F="../opt/v/ff9 -nostdin";s=$1;L=$2;D=seg6_$s$L;B=base/$s$L.mkv;mkdir -p base $D
if [ ! -s $B ];then
for i in $(seq 0 23);do a=$((i*39));b=$((a+39));[ $b -gt 933 ]&&b=933;echo $(printf %02d $i) $a $b;done|WORDS=0 SITE=$s L=$L D=$D xargs -P 4 -L 1 sh -c 'nice -n 3 ../ad/bl/bin/python s12/comp5.py $D/$0.mkv $1 $2 </dev/null || echo BAD $0'
for f in $D/??.mkv;do echo "file '$PWD/$f'";done >$D/l.txt;$F -loglevel error -y -f concat -safe 0 -i $D/l.txt -c copy $B;fi
../ad/bl/bin/python s12/layer.py $s $L
A="-f f32le -ar 48000 -ac 2 -i mix6$s$L.f32"
I=$($F -nostats -hide_banner $A -map 0:a -af ebur128=framelog=quiet -f null - 2>&1 | grep -oE "I: +-[0-9.]+" | grep -oE "\-[0-9.]+")
P="setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv";W="scale=out_color_matrix=bt709:out_range=tv,format=yuva444p"
$F -loglevel error -y -i $B -loop 1 -framerate 30 -i w_$s/${L}_cap.png -loop 1 -framerate 30 -i w_$s/${L}_pill.png $A -filter_complex "[1]format=rgba,fade=out:st=26.6:d=0.3:alpha=1,$W[c];[2]format=rgba,fade=out:st=27.4:d=0.3:alpha=1,$W[p];[0:v]$P,format=yuv444p[v];[v][c]overlay=shortest=1:format=yuv444[w];[w][p]overlay=shortest=1:format=yuv444,format=yuv420p,noise=c0s=4:c0f=t,$P[o];[3:a]volume=$(python3 -c "print(-14-($I))")dB,alimiter=limit=0.8:level=0[a]" -map "[o]" -map "[a]" -c:v libx264 -preset fast -crf 18.5 -maxrate 14M -bufsize 21M -profile:v high -level 4.2 -g 60 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $3;echo DONE $3
