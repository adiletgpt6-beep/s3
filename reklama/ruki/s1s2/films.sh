# films.sh : all the films, one after another, as soon as the pages are shot; what is ready is skipped
nm(){ case $1 in ky) echo kyrgyz;; ru) echo russkiy;; kk) echo kazakhskiy;; uz) echo uzbekskiy;; tr) echo turetskiy;; en) echo angliyskiy;; esac; }
for l in ky ru kk uz tr en;do for s in s1 s2 s3;do o=out/v6/${s^^}-$(nm $l).mp4;[ -s $o ]&&continue
until grep -q DONE shot7_${s}_$l.log 2>/dev/null;do sleep 5;done;bash s12/film6.sh $s $l $o;done;done;echo FINISHED
