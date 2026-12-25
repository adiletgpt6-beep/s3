"""plate2.py night|day out.exr w h spp : the hall for the other two versions (Blender)"""
import os,sys
sys.path.insert(0,os.environ['AD']+'/k');a=sys.argv
import stage as ST,film as F
from film import *
k=a[1];sm,rm=ST.silk_mat,ST.rose_mat
COL=dict(night=dict(silk=((.0016,.0035,.013),(.010,.024,.075)),drape=((.0022,.0045,.017),(.014,.032,.095))),day=dict(silk=((.60,.49,.36),(.90,.82,.70)),drape=((.66,.56,.43),(.92,.86,.76))))[k]
ST.silk_mat=lambda n='silk',*c:sm(n,*COL.get(n,c))
if k=='day': ST.rose_mat=lambda n,e,d,trans=.28:rm(n,*{'ra':((.90,.50,.46),(.72,.24,.22)),'rb':((.94,.68,.62),(.84,.42,.36)),'rc':((.96,.86,.80),(.90,.66,.56))}[n],trans)
reset();fl=Film(400,400,1,[400]);A=ST.build(light='dusk' if k=='night' else True);hoop(A);A.phone.location=(0,0,-9);R=random.Random(4)
if k=='night':
    A.up.data.energy*=1.6
    for x,y,h in((-.45,1.9,.42),(.42,1.7,.30),(-.15,2.4,.62),(.2,2.9,.5),(-1.9,1.2,.5),(1.95,1.1,.6)): ST.candle(A.b,x,y,h)
else: A.key.data.energy*=1.5;A.up.data.energy*=.55
fl.cam(lambda t:((.10,-3.05,1.46),(0,.25,1.40),44,(0,-.75,1.2),0),1.25)
setup(int(a[3]),int(a[4]),int(a[5]),0,5);s=bpy.context.scene;s.frame_set(400);s.render.use_file_extension=False;s.render.filepath=a[2];bpy.ops.render.render(write_still=True)
