# LANGKEY: OPEN (semitones from A flat major) FXS (semitones from D major). snd4.py SONG.f32 OUT.f32  -> snd3.py in another key
import os,sys
O=int(os.environ['OPEN']);X=int(os.environ['FXS']);out=sys.argv[2]
src=open('snd3.py').read()
src=src.replace("return 440*2**((m-69)/12)","return 440*2**((m-69+%d)/12)"%O)
i=src.index("for a,b in(('1174.7'");j=src.index("\n",i)
k=2**(X/12);FQ=('1174.7','1480','1760','2349.3','2960');src=src[:i]+"for n,a in enumerate(%r): src=src.replace(a,'FQ_'+'abcde'[n])\nfor n,b in enumerate(%r): src=src.replace('FQ_'+'abcde'[n],b)"%(FQ,tuple('%.1f'%(float(f)*k) for f in FQ))+src[j:]
src=src.replace("exec(src)","src=src.replace('../ad/snd/fx.f32',os.environ['FXF']);exec(src)",1).replace("mix3ky.f32",out)
exec(src)
