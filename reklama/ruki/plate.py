"""the room of the 3D ad without the phone: plate.py out.exr w h spp"""
import os,sys
sys.path.insert(0,os.environ['AD']+'/k');a=sys.argv
import film as F
from film import *
fl=None
reset();fl=Film(400,400,1,[400]);A=build();hoop(A);A.phone.location=(0,0,-9);B=A.bloom
fl.cam(lambda t:((.10,-3.05,1.46),(0,.25,1.40),44,(0,-.75,1.2),0),1.25)
setup(int(a[2]),int(a[3]),int(a[4]),0,5)
s=bpy.context.scene;s.frame_set(400);s.render.use_file_extension=False;s.render.filepath=a[1];bpy.ops.render.render(write_still=True)
