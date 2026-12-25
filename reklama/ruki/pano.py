# pano.py in.jpg out.png yaw pitch fov : vertical 1080x1920 view out of a 360 picture
import sys,numpy as np,cv2
i,o,yaw,pit,fov=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]);m=cv2.imread(i);H,W=m.shape[:2]
w,h=(1080,1920) if len(sys.argv)<7 else (270,480);f=h/2/np.tan(np.radians(fov/2));x,y=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2);p,t=np.radians(pit),np.radians(yaw)
z=np.full(x.shape,f);n=np.sqrt(x*x+y*y+f*f);x,y,z=x/n,-y/n,z/n;y,z=y*np.cos(p)+z*np.sin(p),z*np.cos(p)-y*np.sin(p);lon=np.arctan2(x,z)+t;lat=np.arcsin(y)
cv2.imwrite(o,cv2.remap(m,((lon/2/np.pi+.5)%1*W).astype('f4'),((.5-lat/np.pi)*H).astype('f4'),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP))
