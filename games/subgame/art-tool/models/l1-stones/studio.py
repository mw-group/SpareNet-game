import bpy,bmesh,sys,os,math,subprocess
from mathutils import Vector,Matrix
from layout import *
import numpy as np
def render(obs,args):
 sc=bpy.context.scene
 for ob in obs.values():ob.hide_render=True
 mat=bpy.data.materials.new('set');mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/play.png'));tex.interpolation='Linear'
 em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
 review='review' in args
 names=[n for n in obs if n in args] or list(obs)
 W,H,rows=layout(names,review)
 if 'distance' in args:
  import viewing
  W,H,rows=viewing.panels()
 contacts=[]
 for name,x,y,w,h,views in rows:
  mesh=obs[name].data.copy()
  bm=bmesh.new();bm.from_mesh(mesh)
  bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=.00001,plane_co=(0,0,floor(name)),plane_no=(0,0,1),clear_inner=True)
  bm.to_mesh(mesh);bm.free()
  mesh.materials.append(mat)
  cw=w/len(views)
  for j,(az,el) in enumerate(views):
   a,e=math.radians(az),math.radians(el)
   view=Matrix(((math.cos(a),math.sin(a),0),(-math.sin(a)*math.sin(e),math.cos(a)*math.sin(e),math.cos(e)),(math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))))
   bound=np.array([view@v.co for v in mesh.vertices]);c=(bound.min(0)+bound.max(0))*.5
   scale=min((cw-26)/np.ptp(bound[:,0]),(h-59)/np.ptp(bound[:,1]))
   if 'distance' in args:scale=1080/(120*math.tan(math.radians(30)))
   dup=bpy.data.objects.new('view',mesh);sc.collection.objects.link(dup)
   dup.rotation_euler=view.to_euler();dup.scale=(scale,)*3
   dup.location=(x+(j+.5)*cw-W*.5-c[0]*scale,H*.5-y-h*.5+12-c[1]*scale,-c[2]*scale)
   def projected(v):
    p=(view@v.co)*scale+dup.location
    return (round(W*.5+p.x,1),round(H*.5-p.y,1))
   for edge in mesh.edges:
    v0,v1=[mesh.vertices[i] for i in edge.vertices]
    if max(v0.co.z,v1.co.z)<floor(name)+.001:
     contacts.append((projected(v0),projected(v1)))
 import json
 with open('tmp/contacts.json','w') as outp:json.dump(contacts,outp)
 camera=bpy.data.cameras.new('paper');cam=bpy.data.objects.new('review',camera)
 sc.collection.objects.link(cam);cam.location=(0,0,2500);camera.type='ORTHO';camera.ortho_scale=max(W,H);camera.clip_end=6000
 sc.camera=cam
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=3 if review else 12;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
 sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
 sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.render.filepath=os.path.abspath('tmp/raw.png')
 bpy.ops.render.render(write_still=True)
 subprocess.run(['python3','paper.py','2' if 'distance' in args else ('1' if review else '0'),*names],check=True)
