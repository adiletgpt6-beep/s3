#!/bin/bash
# sheet.sh out.jpg "frames" file.mp4 ... : one row for every file, the same moments side by side
cd "$(dirname "$0")/.."; o=$1; f=$2; shift 2; n=$(echo $f | wc -w); s=$(for i in $f; do printf 'eq(n\\,%s)+' $i; done); s=${s%+}; k=0; a=
for v in "$@"; do ffmpeg -v error -y -i "$v" -vf "select='$s',scale=${H:-270}:-2:flags=area,tile=${n}x1" -frames:v 1 -fps_mode passthrough t/row$k.png & a="$a -i t/row$k.png"; k=$((k+1)); done; wait
if [ $k -gt 1 ]; then ffmpeg -v error -y $a -filter_complex vstack=$k -q:v 2 $o; else ffmpeg -v error -y $a -q:v 2 $o; fi; ls -la $o
