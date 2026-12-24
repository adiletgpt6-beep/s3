"""light all around as a picture: deep emerald room, warm soft boxes; gives gold its gradients. env.py -> tex/env*.exr"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import numpy as np, OpenEXR
T=AD+'/tex/'
h,w=256,512; v,u=np.mgrid[:h,:w]; az=-((u+.5)/w-.5)*2*np.pi; el=((h-v-.5)/h-.5)*np.pi
D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1)
def box(a,e,wa,he,soft=.12):
    d=(az-np.radians(a)+np.pi)%(2*np.pi)-np.pi; x=np.abs(d)/np.radians(wa/2); y=np.abs(el-np.radians(e))/np.radians(he/2); f=lambda q:1/(1+np.exp((q-1)/soft)); return (f(x)*f(y))[...,None]
def make(name,amb,warm,k):
    up=np.clip(D[...,2:],-1,1); L=np.array(amb)*(.55+.75*np.clip(up,0,1)+.12*np.clip(-up,0,1))
    W=np.array(warm)
    L=L+box(-128,28,16,66)*W*5.2*k+box(-58,34,11,54)*W*4.0*k+box(-90,64,64,18)*W*2.4*k+box(-90,-6,50,10)*np.array([.10,.30,.20])*1.4*k   # behind the camera
    sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)); d=np.abs((az+np.pi/2+np.pi)%(2*np.pi)-np.pi); L=L+((1-sm(.5,1.25,d))*(.10+1.9*sm(-.30,.42,el))*(1-sm(.75,1.2,el))*(.62+.38*np.cos(az*7)))[...,None]*W*k
    L=L+box(90,30,30,30)*W*2.2*k+box(150,40,24,40)*W*3.0*k+box(20,38,18,44)*W*3.0*k+box(0,86,360,20)*W*1.5*k
    a=np.dstack([L.astype(np.float32)]); OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a}).write(T+name)
make('env.exr',(.050,.120,.092),(1.,.80,.54),1.); make('dusk.exr',(.030,.075,.075),(1.,.66,.34),.55)
