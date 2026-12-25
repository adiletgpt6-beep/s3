# lang.sh LANG : the light version in another language
mkdir -p seg_$1; for i in $(seq 0 23); do a=$((i*39)); b=$((a+39)); [ $b -gt 933 ] && b=933; echo $(printf %02d $i) $a $b; done | V=day L=$1 xargs -P 4 -L 1 sh -c 'nice -n 3 ../ad/bl/bin/python comp3.py seg_$L/$0.mkv $1 $2 || echo BAD $L $0 >>lang.err'
bash fin.sh seg_$1 mix2day.f32 out/S3-$1-WhatsApp.mp4
