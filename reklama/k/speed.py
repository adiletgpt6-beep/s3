import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json,numpy as np,math,sys
sh=sys.argv[1]; m=json.load(open(AD+f'/m/meta_{sh}.json')); K=sorted(int(k) for k in m); C=[np.array(m[str(k)]['cam']) for k in K]; P=np.array([c[:3,3] for c in C]); D=np.array([-c[:3,2] for c in C]); v=np.linalg.norm(np.diff(P,axis=0),axis=1); a=np.array([math.degrees(math.acos(min(1,float(D[i]@D[i+1])))) for i in range(len(K)-1)]); st=int(sys.argv[2]) if len(sys.argv)>2 else 5
print('speed',' '.join('%.4f'%x for x in v[::st])); print('turn ',' '.join('%.2f'%x for x in a[::st])); print('max turn %.2f at %d, change of turn max %.2f'%(a.max(),K[int(a.argmax())],np.abs(np.diff(a)).max()))
