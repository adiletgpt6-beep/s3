# mux.sh PICTURE.mp4 MIX.f32 OUT.mp4 : the finished picture untouched + the sound at -14 LUFS
F=../opt/v/ff9;I=$($F -nostats -hide_banner -f f32le -ar 48000 -ac 2 -i $2 -af ebur128=framelog=quiet -f null - 2>&1 | grep -oE "I: +-[0-9.]+" | grep -oE "\-[0-9.]+")
$F -loglevel error -y -i $1 -f f32le -ar 48000 -ac 2 -i $2 -map 0:v -map 1:a -c:v copy -af "volume=$(python3 -c "print(-14-($I))")dB,alimiter=limit=0.8:level=0" -c:a aac -b:a 256k -shortest -movflags +faststart $3
