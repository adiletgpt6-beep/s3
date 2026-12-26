# check.sh FILE… : size, length, loudness, black or frozen picture, silence before the seal opens
F="../opt/v/ff9 -nostdin -hide_banner -nostats"
for f;do r=$($F -i $f -vf "blackdetect=d=0.1:pic_th=.98,scale=270:-2,freezedetect=n=0.0005:d=0.4" -af "silencedetect=n=-60dB:d=0.5,ebur128=framelog=quiet:peak=true" -f null - 2>&1)
grep -E "Error|Invalid" <<<"$r"
echo "$(basename $f) $(du -m $f|cut -f1)MB $(grep -oE 'Duration: [0-9:.]+|[0-9]{4}x[0-9]{4}|[0-9.]+ fps|frame= *[0-9]+' <<<"$r"|tr '\n' ' ') $(grep -oE 'I: +-[0-9.]+ LUFS|Peak: +-?[0-9.]+' <<<"$r"|tr '\n' ' ') black:$(grep -c black_start <<<"$r") freeze:$(grep -oE 'freeze_start: [0-9.]+' <<<"$r"|tr '\n' ' ') sil:$(grep -oE 'silence_(start|end): [0-9.-]+' <<<"$r"|tr '\n' ' ')";done
