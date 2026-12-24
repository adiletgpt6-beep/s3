"""follow.py in out "f0 f1 [variant]" ... : the quieting pass right behind the render: a frame is taken when its neighbours are ready"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from steady import *
i, o = sys.argv[1:3]; os.makedirs(o, exist_ok=True)
for j in sys.argv[3:]:
    q = j.split(); a, b = int(q[0]), int(q[1]); v = q[2] if len(q) > 2 else ''; s = Steady(i, v)
    for n in range(a, b+1):
        p = f'{o}/{n:04d}{v}.exr'
        if os.path.exists(p): continue
        f0, f1 = shot(n)
        while not all(os.path.exists(s.path(k)) and time.time()-os.path.getmtime(s.path(k)) > 4 for k in range(max(f0, n-2), min(f1, n+2)+1)): time.sleep(1)
        x, m, _ = s.frame(n); write(p+'.tmp', x, m); os.rename(p+'.tmp', p)
    print('done', j, time.strftime('%T'), flush=True)
print('ALL', flush=True)
