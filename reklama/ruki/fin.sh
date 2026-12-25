# fin.sh segdir mix out : the pieces and the sound together
for f in $1/??.mkv;do echo "file '$PWD/$f'";done >$1/l.txt
../opt/v/ff9 -loglevel error -y -f concat -safe 0 -i $1/l.txt -f f32le -ar 48000 -ac 2 -i $2 -vf "scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" -af "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000" -c:v libx264 -preset fast -crf 18.5 -maxrate 14M -bufsize 21M -profile:v high -level 4.2 -g 60 -c:a aac -b:a 256k -shortest -movflags +faststart $3
