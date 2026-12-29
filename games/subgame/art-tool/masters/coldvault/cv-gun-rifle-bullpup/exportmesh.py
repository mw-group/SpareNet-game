import numpy as np, bpy, math, os, pickle
def dump(P,path):
 data=[]
 for o,name,mat,bone in P:
  m=o.data
  v=np.array([v.co[:] for v in m.vertices])
  f=np.array([p.vertices[:] for p in m.polygons])
  data.append(dict(name=name,v=v,f=f,mat=mat,bone=bone))
 with open('tmp/'+path+'.pkl','wb') as fi:pickle.dump(data,fi,protocol=4)
def clay(P):
 from mathutils import Vector
 sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH'
 sc.display.shading.color_type='OBJECT';sc.display.shading.light='STUDIO'
 sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH'
 sc.display.shading.curvature_ridge_factor=1.45;sc.display.shading.curvature_valley_factor=1.5
 sc.display.shading.show_specular_highlight=True
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('neutral');sc.world.color=(.45,.44,.42)
 for o,n,m,b in P:
  o.color={'sand':(.58,.44,.27,1),'tan':(.49,.34,.18,1),'rubber':(.055,.046,.038,1),'mag':(.095,.113,.131,1)}.get(m,(.063,.075,.092,1))
 bpy.ops.object.camera_add()
 c=sc.camera=bpy.context.object;c.data.type='ORTHO';c.data.clip_end=5000
 for j,d in enumerate([(-1,0,0),(.95,.48,.28),(-.62,-1,.48),(0,1,0),(0,-1,0)]):
  target=Vector((0,50,18));c.location=target+Vector(d)*1200;c.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
  c.data.ortho_scale=[700,705,554,356,356][j]
  sc.render.resolution_percentage=100;sc.render.resolution_x=1400 if j<3 else 700;sc.render.resolution_y=700
  sc.render.filepath=os.path.abspath('tmp/clay%d.png'%j);bpy.ops.render.render(write_still=True)
