# newcover.sh SITE LANG FILM.mp4 : only the first two seconds again (another cover); from the key frame at 2.0 s the film is copied as it is
F=../opt/v/ff9;s=$1;L=$2;T=hd_$s$L;mkdir -p $T;[ -s $T/h.mkv ]||SITE=$s L=$L ../ad/bl/bin/python s12/comp5.py $T/h.mkv 0 33||exit 1
bash s12/withcover.sh $T/h.mkv mix5$s$L.f32 cov/${s}_$L.jpg $T/h.mp4
$F -loglevel error -y -i $T/h.mp4 -an -c copy -frames:v 60 -f mpegts $T/a.ts
$F -loglevel error -y -ss 2 -i $3 -an -c copy -f mpegts $T/b.ts
printf "file a.ts\nduration 2\nfile b.ts\n" >$T/l.txt
$F -loglevel error -y -f concat -safe 0 -i $T/l.txt -i $3 -map 0:v -map 1:a -c copy -movflags +faststart $T/o.mp4
n=$($F -hide_banner -i $T/o.mp4 -map 0:v -f null - 2>&1|grep -oE "frame= *[0-9]+"|tail -1);echo $s $L $n $($F -hide_banner -i $T/o.mp4 2>&1|grep -oE "Duration: [0-9:.]+")
$F -loglevel error -y -i $T/o.mp4 -vf "select='between(n,24,39)+between(n,56,63)',scale=180:-2,tile=8x3" -fps_mode passthrough -frames:v 1 $T.jpg
