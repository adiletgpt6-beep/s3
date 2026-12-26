import cv2,sys,glob,numpy as np
o=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.jpg')):
    q=cv2.resize(cv2.imread(f),(150,330));cv2.putText(q,'%.1f'%(int(f[-8:-4])/30),(4,14),0,.45,(0,0,255),1);o.append(q)
while len(o)%14:o.append(o[-1]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+14]) for i in range(0,len(o),14)]))
