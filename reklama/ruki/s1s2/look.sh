# look.sh LANG "n,n ..." site... : stills on one sheet
L=$1;N=$2;shift 2;rm -f st_*_${L}_*.jpg;for s in $@; do for n in $N; do echo $s $n; done; done | xargs -P 4 -L 1 sh -c "SITE=\$0 L=$L $PY s12/comp5.py still x \$1 2>&1 | tail -3"
for s in $@; do $PY -c "
import cv2,numpy as np,glob
f=sorted(glob.glob('st_${s}_${L}_*.jpg'));q=[cv2.resize(cv2.imread(x),(270,480),interpolation=cv2.INTER_AREA) for x in f];q+=[q[0]*0]*(-len(q)%8)
cv2.imwrite('look_$s.png',np.vstack([np.hstack(q[i:i+8]) for i in range(0,len(q),8)]))"; done
