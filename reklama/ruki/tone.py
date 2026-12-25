import OpenEXR,numpy as np,cv2,sys
for f in sys.argv[1:]:
    a=OpenEXR.File(f+'.exr').channels()['ViewLayer.Combined'].pixels[...,:3];a=np.maximum(a,0);a=a*(2.51*a+.03)/(a*(2.43*a+.59)+.14);cv2.imwrite(f+'.png',((np.clip(a,0,1)**(1/2.2))*255).astype('u1')[...,::-1])
