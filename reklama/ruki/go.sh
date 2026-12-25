i=0;for ((a=0;a<831;a+=52));do b=$((a+52));[ $b -gt 831 ]&&b=831;printf '%02d %d %d\n' $((a/52)) $a $b;done|xargs -P 4 -L 1 sh -c 'nice -n 3 ../ad/bl/bin/python comp2.py seg2/$0.mkv $1 $2 2>>seg2/err.txt && echo $0 >>seg2/done.txt'
echo ALL >>seg2/done.txt
