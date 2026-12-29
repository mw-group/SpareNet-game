import bpy,os,numpy as np,math
from mathutils import Vector,Matrix
import form as F
from form import unit
# Blender mesh assembly. Preserve the parametric UVs while triangulating concave forging cheeks.
def create(tool,level):
 verts=[];faces=[];tex=[];mats=[];pid=[];joints=[]
 for p in F.parts:
  if p.tool!=tool:continue
  v,f,u,m=p.geo(level)
  i=len(verts)
  verts.extend(v);faces.extend([[i+l for l in poly] for poly in f]);tex.extend(u);mats.extend(m);pid.extend([p.id]*len(f));joints.extend([p.joint]*len(v))
 me=bpy.data.meshes.new(tool+'-'+level)
 me.from_pydata(verts,[],faces);me.update()
 # sharp ridges on the game mesh. Densified high fillets roll the light across the edge.
 me.set_sharp_from_angle(angle=math.radians(58 if level!='high' else 78))
 uv=me.uv_layers.new(name='Workshop')
 uv.data.foreach_set('uv',np.concatenate(tex).astype('f').ravel())
 me.update();me.calc_loop_triangles()
 ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob)
 return ob,np.array(mats),np.array(pid),np.array(joints)
def extract(obj,mats,pid,joints):
 me=obj.data
 def read(prop,key,n,dtype):
  r=np.empty((len(prop),n),dtype=dtype)
  prop.foreach_get(key,r.ravel());return r
 xyz=read(me.vertices,'co',3,'f');index=read(me.loops,'vertex_index',1,'i')[:,0]
 n=read(me.corner_normals,'vector',3,'f')
 uv=read(me.uv_layers[0].data,'uv',2,'f')
 tri=read(me.loop_triangles,'loops',3,'i');face=read(me.loop_triangles,'polygon_index',1,'i')[:,0]
 # angle defect per edge length for cavity dust and broken enamel
 polys=read(me.polygons,'normal',3,'f');loopface=np.repeat(np.arange(len(polys)),read(me.polygons,'loop_total',1,'i').ravel())
 first=read(me.polygons,'loop_start',1,'i').ravel()
 delta=xyz[index]-xyz[index[first[loopface]]]
 # volume-weighted mean curvature from neighbouring facet normals
 l=tri[:,[0,1,2]].ravel();r=tri[:,[1,2,0]].ravel()
 a=index[l];b=index[r]
 fn=polys[loopface[l]];v=xyz[b]-xyz[a]
 area=np.linalg.norm(np.cross(xyz[index[tri[:,1]]]-xyz[index[tri[:,0]]],xyz[index[tri[:,2]]]-xyz[index[tri[:,0]]]),axis=1)
 # geometric normals averaged on each weld including boundary edges
 smooth=unit(np.stack([np.bincount(index,weights=polys[loopface,i],minlength=len(xyz)) for i in range(3)],axis=-1))
 d=(unit(v)*(smooth[b]-smooth[a])).sum(axis=1)
 cur=np.bincount(a,weights=d,minlength=len(xyz))/np.maximum(1,np.bincount(a,minlength=len(xyz)))
 me.calc_tangents(uvmap="Workshop")
 tangent=np.column_stack([read(me.loops,'tangent',3,'f'),read(me.loops,'bitangent_sign',1,'f')])
 return dict(x=xyz[index],n=n,t=tangent,uv=uv,f=tri,m=mats[face],p=pid[face],c=cur[index],j=joints[index])
def savegeo(k,l):
 src=create(k,l)
 d=extract(*src)
 np.savez('tmp/'+k+l+'.npz',**d)
 return src
palette=['D58B16','32343A','9E9588','282526','B5874F','AE3021','DCCEA8','100E0C','282828','413D38','28262A','FFE0AC','E6DAAE','D3D3CB','DBC689','CE3210','C99228','444143','6F6964','B9A68E']
def plain(src):
 obj,mats,_,_=src
 for col in palette:
  m=bpy.data.materials.new(col);m.diffuse_color=(*[(int(col[i:i+2],16)/255.)**2.2 for i in [0,2,4]],1);obj.data.materials.append(m)
 obj.data.polygons.foreach_set('material_index',mats.astype('i'))
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.45;sh.cavity_valley_factor=1.8
 sc.display.matcap_ssao_distance=0.03
 sc.display.render_aa='8'
 sc.world=bpy.data.worlds.new('studio');sc.world.color=(.27,.29,.30)
 sc.render.film_transparent=False;sc.view_settings.view_transform='Standard'
 return sc
def camera(sc):
 cam=bpy.data.cameras.new('proof');o=bpy.data.objects.new('proof',cam);sc.collection.objects.link(o);sc.camera=o
 cam.clip_start=.01;cam.clip_end=12
 return o
def look(cam,at,delta,width):
 cam.location=Vector(at)+Vector(delta).normalized()*1.7
 cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.sensor_fit='HORIZONTAL';cam.data.ortho_scale=width
def render(sc,file,w,h):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
 bpy.ops.render.render(write_still=True)
def proofs():
 import json;json.dump([(p.tool,p.name) for p in F.parts],open("tmp/names.json","w"))
 sc=setup();cam=camera(sc)
 for k in ['drill','cutter']:
  for l in ['high','view','world']:
   src=savegeo(k,l);obj=src[0]
   print(k,l,len(obj.data.loop_triangles))
   if l=='view':
    ob=obj;view_src=src
   else:obj.hide_render=True
  obj=ob
  plain(view_src)
  obj.scale=(.001,)*3
  for j,dr in enumerate([(-1,0,0),(1,.58,.3),(-.58,-1,.45),(0,-1,0),(0,1,0)]):
   at=((-0.032,.24,.014) if k=='drill' else (-.018,.19,.028))
   look(cam,at,dr,(.61 if k=='drill' else .51) if j<3 else .34)
   render(sc,k+str(j),900,520 if j<3 else 820)
  obj.hide_render=True
