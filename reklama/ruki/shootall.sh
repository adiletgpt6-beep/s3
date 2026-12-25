# the pages of the invitation in the other languages: lang from:to, 4 at a time
cd shoot; [ -f ../serve.pid ] && kill $(cat ../serve.pid) 2>/dev/null
python3 -m http.server 4351 -d ../site/out >/dev/null 2>&1 & echo $! >../serve.pid; sleep 1
for l in ru kk uz tr en; do for w in 0:4.7 12.7:16.5 16.53:20.2 20.23:24.1; do echo $l $w; done; done | xargs -P 4 -L 1 sh -c 'nice -n 3 node screens.cjs out=../scr_$0 win=$1 every=1 lang=$0 dsf=2 q=93 css=clean.css port=4351 flip=13.3 >../shot_$0-${1%:*}.log 2>&1'
kill $(cat ../serve.pid); rm ../serve.pid
