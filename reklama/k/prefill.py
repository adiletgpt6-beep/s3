"""prefill.py W plates : counts what is under the words for all languages at once (see Comp.pre) as soon as the quieted plates are there"""
import os, sys, time; os.environ['PRE'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from comp import *
W, pl = int(sys.argv[1]), sys.argv[2]; C = Comp('ru', W, pl)
for a, b in ((70, 134), (208, 279), (569, 640), (641, 758), (280, 387)):
    for n in range(a, b+1):
        while not os.path.exists(f'{pl}/{n:04d}.exr'): time.sleep(1)
        if not os.path.exists(f'{pl}/pre{W}-{n:04d}.npy'): C.pre(n)
    print('done', a, b, time.strftime('%T'), flush=True)
print('ALL', flush=True)
