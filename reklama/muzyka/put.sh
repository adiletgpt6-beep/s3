# put.sh RAW.f32 NAME [LIMIT] : one cut round -> public/media/NAME.m4a and NAME-s.webm at -12.2 LUFS
F=/tmp/claude-0/s/656980585827/scratchpad/opt/v/ff9;M=/home/user/s3/public/media;R="-f f32le -ar 48000 -ac 2 -i $1"
I=$($F -nostats -hide_banner $R -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^ +I:" | tail -1 | grep -oE "\-[0-9.]+");A="volume=$(python3 -c "print(-12.2-($I))")dB,afade=t=in:d=0.004,alimiter=limit=${3:-0.95}:level=0"
$F -loglevel error -y $R -af $A -ar 44100 -c:a aac -b:a 88k -movflags +faststart $M/$2.m4a & $F -loglevel error -y $R -af $A -c:a libopus -b:a 36k -vbr on $M/$2-s.webm & wait
ls -la $M/$2*;$F -nostats -hide_banner -i $M/$2.m4a -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "Duration|^ +(I|Peak):";$F -loglevel error -y -i $M/$2.m4a -c:a libopus -b:a 48k $2.webm
