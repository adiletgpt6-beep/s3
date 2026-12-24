"""boil.py dir f0 f1: how much a picture still boils once its motion is taken out (mean abs residual in 1/255, median over pixels of slow areas)"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys; sys.path.insert(0,AD+'/k'); from steady import *
s=Steady(sys.argv[1]); f0,f1=int(sys.argv[2]),int(sys.argv[3]); R=[];Q=[]; fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for n in range(f0,f1):
    a=s.get(n);b=s.get(n+1);f=fl.calc(a[3],b[3],None);H,W=a[3].shape;X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));w=cv2.remap(b[2],X+f[...,0],Y+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);d=np.abs(cv2.GaussianBlur(w,(0,0),1.)-cv2.GaussianBlur(a[2],(0,0),1.)).mean(-1)*255;R.append(np.median(d));Q.append(np.percentile(d,90))
print(sys.argv[1],'boil median %.2f p90 %.2f'%(np.mean(R),np.mean(Q)))
