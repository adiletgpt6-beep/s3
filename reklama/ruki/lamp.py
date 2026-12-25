"""lamp.py out.exr : one paper lantern, transparent around"""
import os,sys
sys.path.insert(0,os.environ['AD']+'/k')
from film import *
reset();o=ob('ln',lantern_me({'pg':gold('pg',.2)}));fl=Film(400,400,1,[400]);fl.cam(lambda t:((0,-4,.25),(0,0,.47),85,None,0),16);setup(256,320,48,0,4,True);s=bpy.context.scene;s.frame_set(400);s.render.film_transparent=True;s.render.use_file_extension=False;s.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
