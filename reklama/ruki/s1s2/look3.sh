# look3.sh NAME : check the three films of a language and put 10 pictures of each on one sheet (st.jpg)
for s in S1 S2 S3;do bash s12/check.sh out/v6/$s-$1.mp4 & done;wait
F="../opt/v/ff9 -nostdin -loglevel error -y";for s in S1 S2 S3;do $F -i out/v6/$s-$1.mp4 -vf "fps=1/3.05,scale=200:-2,tile=10x1" -frames:v 1 lk_$s.jpg & done;wait
$F -i lk_S1.jpg -i lk_S2.jpg -i lk_S3.jpg -filter_complex vstack=3 -frames:v 1 st.jpg
