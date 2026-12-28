"""Rebuild Satsuma with node blender.mjs make.py
Optional -- preview renders additional angles. -- all renders poses for all clips.
-- cached reuses the latest skin solve, if present.
"""
import bpy, numpy as np, os, sys, json
from mathutils import Vector, Matrix
from math import pi,sin,cos,sqrt,atan2
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=base+'/refs/sp-moves.glb',bone_heuristic='BLENDER')
for o in list(scene.objects):
    if o.type=='ARMATURE': rig=o
    else:bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.materials): bpy.data.materials.remove(m,do_unlink=True)
rig.animation_data_clear()
rig.animation_data_create()
def pose(name=None,fr=0):
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
 if name:
  a=bpy.data.actions[name]
  rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
 scene.frame_set(fr);bpy.context.view_layer.update()
import bmesh,collections
import sculpt as S
from mathutils.bvhtree import BVHTree
S.build();S.finish()
keys=list(S.rects)
inds=sorted(set(i for n,f,t in S.F for i in f));remap={k:i for i,k in enumerate(inds)}
weights=[S.W[i] for i in inds]
def surface():
 mesh=bpy.data.meshes.new('Tiger')
 mesh.from_pydata([S.P[i] for i in inds],[],[[remap[v] for v in p] for n,p,u in S.F])
 for k in keys:mesh.materials.append(bpy.data.materials.new(k))
 uv=mesh.uv_layers.new(name='UVMap')
 for f,(n,p,u) in zip(mesh.polygons,S.F):
  f.material_index=keys.index(n)
  x,y,X,Y=S.rects[n]
  for j,(a,b) in zip(f.loop_indices,u):
   if n=='tail':a,b=b,a
   uv.data[j].uv=((x+(X-x)*a)/1024,1-(Y+(y-Y)*b)/1024)
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 print('volume',bm.calc_volume(),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
 bm.to_mesh(mesh);bm.free();mesh.update()
 v=np.array([tuple(d.co) for d in mesh.vertices])
 nr=np.array([tuple(d.normal) for d in mesh.vertices])
 f=np.array([list(d.vertices) for d in mesh.polygons])
 regions=np.array([d.material_index for d in mesh.polygons])
 uv=np.array([tuple(d.uv) for d in mesh.uv_layers[0].data]).reshape(-1,3,2)
 tag=[keys[r] for r in regions]
 print(v.shape,f.shape)
 bpy.data.meshes.remove(mesh)
 return v,nr,f,uv,tag,regions

import fit
if "cached" not in args or not (os.path.isfile('tmp/relax.json') and os.path.isfile('tmp/matrices.npz')):
 aM=[];names=[]
 for an in bpy.data.actions:
  pose(an.name,0)
  for frame in range(0,round(an.frame_range[1])+1):
   scene.frame_set(frame)
   aM.append([np.array(b.matrix @ b.bone.matrix_local.inverted())[:3] for b in rig.pose.bones])
   names.append((an.name,frame))
 np.savez('tmp/matrices.npz',M=aM,bones=[b.name for b in rig.pose.bones],names=names)
 pose()
 v,nr,f,uv,tag,regions=surface()
 fit.relax(v,f,tag,weights)
for key,(pt,wt) in json.load(open("tmp/relax.json")).items():
 i=int(key)
 S.P[inds[i]]=pt
 weights[i]={k:t/sum(wt.values()) for k,t in wt.items()}
# Keep a rounded silhouette across the palms and at the elbow after fitting.
for nm,ring in S.arm_rings:
 for k,row in enumerate(ring[1:]):
  pos=np.array([S.P[j] for j in row]);center=pos.mean(0)
  puff=[.008,.032,.064,.057,.045,.06,.084,.13,.19,.20,.16][k]
  for j,q in zip(row,pos):S.P[j]=q+(q-center)*puff
thumbskin={i for n,poly,_ in S.F if n.startswith("thumb") for i in poly}
palms={i for n,poly,_ in S.F if n.startswith("arm") for i in poly}
for i in thumbskin-palms:
 q=np.array(S.P[i]);q[1]-=.011;q[0]*=.988;S.P[i]=q
v,nr,f,uv,tag,regions=surface()
def chk(v):
 tree=BVHTree.FromPolygons(v,f,all_triangles=True)
 collisions=[(a,b) for a,b in tree.overlap(tree) if a<b and set(f[a]).isdisjoint(f[b])]
 print('crossings',len(collisions),collections.Counter(tuple(sorted((tag[a],tag[b]))) for a,b in collisions).most_common(20))
 return collisions,tree
col,tree=chk(v)
for a,b in col:print(tag[a],tag[b],v[f[a]].mean(axis=0).round(3),v[f[b]].mean(axis=0).round(3))
assert not col
if "quick" not in args or "audit" in args:fit.report(v,f,tag,weights,4 if "quick" in args else 1)

def ao_bake(samples):
 dirs=[Vector((cos(a)*r,sin(a)*r,z)) for a,z in [(2.399963*i,1-2*(i+.5)/samples) for i in range(samples)] for r in [sqrt(1-z*z)]]
 ao=[]
 for p,n in zip(v,nr):
  normal=Vector(n);q=Vector(p)+normal*.002
  shade=0
  for ray in dirs:
   b=normal.dot(ray)
   if b<=0:continue
   t=tree.ray_cast(q,ray,.28)[3]
   if t is not None:shade+=b*(1-t/.28)**2
  ao.append(4*shade/samples)
 return np.array(ao)
ao=ao_bake(120 if 'quick' in args else 300)
def bind():
 obs=[]
 for nm in ['body','team']:
  team=nm=='team'
  ix=[i for i,r in enumerate(tag) if (r in S.team)==team]
  keep,tri=np.unique(f[ix],return_inverse=True)
  me=bpy.data.meshes.new(nm);me.from_pydata(v[keep].tolist(),[],tri.reshape(-1,3).tolist())
  me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[ix].astype('f').ravel())
  for p in me.polygons:p.use_smooth=True
  me.update()
  me.normals_split_custom_set_from_vertices(nr[keep].tolist())
  ob=bpy.data.objects.new(nm,me);scene.collection.objects.link(ob)
  ob.parent=rig
  for b in rig.data.bones:ob.vertex_groups.new(name=b.name)
  for j,i in enumerate(keep):
   for k,w in weights[i].items():ob.vertex_groups[k].add([j],w,'REPLACE')
  ob.modifiers.new('Armature','ARMATURE').object=rig
  obs.append(ob)
 return obs
objects=bind()
def setup_render():
 scene.render.engine='CYCLES'
 scene.cycles.device='CPU'; scene.cycles.samples=3
 scene.cycles.max_bounces=0;scene.cycles.use_denoising=False
 scene.render.film_transparent=True
 scene.render.image_settings.file_format='PNG'
 scene.render.image_settings.color_mode='RGBA'
 scene.render.resolution_percentage=100
 scene.view_settings.view_transform='Standard'
 scene.render.filter_size=1.05
 ca=bpy.data.cameras.new('proof');cam=bpy.data.objects.new('proof',ca)
 scene.collection.objects.link(cam);scene.camera=cam
 ca.type='ORTHO'
def material(img):
 for j,ob in enumerate(objects):
  m=bpy.data.materials.new(('Satsuma','team')[j]);m.use_nodes=True;ob.data.materials.append(m)
  nt=m.node_tree;nt.nodes.clear()
  em=nt.nodes.new('ShaderNodeEmission')
  out=nt.nodes.new('ShaderNodeOutputMaterial')
  image=nt.nodes.new('ShaderNodeTexImage');image.image=img
  mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
  mult.inputs[2].default_value=(1,.022,.044,1) if j==1 else (1,1,1,1)
  nt.links.new(image.outputs[0],mult.inputs[1]);nt.links.new(mult.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
def render(path,az=0,el=0,size=500,height=None,scale=1.54,center=(0,0,.71)):
 cam=scene.camera;ca=cam.data
 ca.ortho_scale=scale;az*=pi/180;el*=pi/180
 dir=Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 cam.location=Vector(center)+dir*(6 if ca.type=='PERSP' else 5);cam.rotation_euler=(-dir).to_track_quat('-Z','Y').to_euler()
 scene.render.resolution_x=size;scene.render.resolution_y=height or size
 scene.render.filepath=base+'/tmp/'+path+'.png'
 bpy.ops.render.render(write_still=True)
import paint
rgb=paint.paint(v,nr,ao,f,uv,regions,keys)
im=bpy.data.images.new('Satsuma',width=1024,height=1024,alpha=False)
im.pixels.foreach_set(np.flipud(np.dstack([rgb/255,np.ones((1024,1024))])).astype('f').ravel())
im.update()
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=97
scene.view_settings.view_transform='Standard'
im.save_render(base+'/tmp/wool.jpg',scene=scene)
tex=bpy.data.images.load(base+'/tmp/wool.jpg')
material(tex)
setup_render()
if 'preview' in args:
 pose()
 for i,az in enumerate([0,60,100,180,-36]):render('p'+str(i),az,3 if i<4 else 23,630)
 for i,(an,fr) in enumerate([('idle',3),('glad',7),('sad',20),('fall-back',4),('dizzy',5),('knead',23)]):
  pose(an,fr);render('a'+str(i),0,6,540,scale=1.72)
def contact_sheet():
 seq=[]
 for a in bpy.data.actions:
  for fr in [0,.22,.47,.70,.91]:
   frame=round(a.frame_range[1]*fr);pose(a.name,frame)
   pv=np.vstack([np.array([tuple(v.co) for v in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]) for ob in objects])
   az=[0,-32,14,48,-142][len(seq)%5]
   height=12 if 'fall' not in a.name and 'up' not in a.name else 30
   render('c'+str(len(seq)),az,height,320,scale=1.83,center=(pv.min(axis=0)+pv.max(axis=0))*.5)
   seq.append((a.name,frame))
 with open('tmp/seq','w') as fp:json.dump(seq,fp)
import motion
motion.export(objects)
stats,rows,bones=motion.check()
def reimport():
 global rig,objects
 for o in objects+[rig]:bpy.data.objects.remove(o,do_unlink=True)
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 bpy.ops.import_scene.gltf(filepath=base+'/out/sp-tiger.glb',bone_heuristic='BLENDER')
 objects=[bpy.data.objects[n] for n in ['body','team']]
 for o in objects:o.data.materials.clear()
 rig=bpy.data.objects['Snowball'];rig.animation_data_clear();rig.animation_data_create()
 material(tex)
 pose()
def show_snowball():
 # A separate game prop, used only after export in the knead and throw proofs.
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1)
 ob=bpy.context.object
 ob.name='Snowball for sheet'
 me=ob.data
 attr=me.color_attributes.new(name='Snow',type='FLOAT_COLOR',domain='POINT')
 d=np.array([tuple(v.co) for v in me.vertices])
 x,y,z=d.T
 t=(.46*z-.23*x-.14*y+.50).clip(0,1)
 flake=paint.noise(11*x,11*y,11*z)
 srgb=paint.blend(np.array([157.,147.,225.]),[255,198,191],paint.E(t/.51))
 srgb=paint.blend(srgb,[255.,248,221],paint.E((t-.125)/.52))
 srgb+=paint.col(flake*10+np.maximum(flake-1,0)*18)
 for i,v in enumerate(me.vertices):
  v.co*=1+.014*flake[i]+.026*sin(4*v.co.x+2*v.co.z)
  attr.data[i].color=(*np.power(np.clip(srgb[i]/255,0,1),2.2),1)
 mat=bpy.data.materials.new('Packed snow');mat.use_nodes=True;me.materials.append(mat)
 nt=mat.node_tree;nt.nodes.clear()
 out=nt.nodes.new('ShaderNodeOutputMaterial')
 em=nt.nodes.new('ShaderNodeEmission')
 clr=nt.nodes.new('ShaderNodeVertexColor');clr.layer_name='Snow'
 nt.links.new(clr.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
 ob.hide_render=True
 return ob
def fitted(path,a,frame,az=0,el=4,size=550,wide=1.11):
 pose(a,frame)
 ball.hide_render=path not in ('view04','view05')
 if not ball.hide_render:
  ball.location=rig.pose.bones['hold.R'].head
  ball.scale=(.105,)*3 if a=='knead' else (.112,)*3
 if path in ['view00','view01','view02']:
  # Turnaround pose. Relax the mouth, smile for camera.
  prev={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
  rig.animation_data.action=None
  for name,mat in prev.items():
   if name.startswith(('mouth','brow','lid','ear','tongue','jaw')):mat=Matrix.Identity(4)
   if name=='jaw':mat=Matrix.Rotation(.133,4,'X')
   if name.startswith('hand.'):mat=mat@Matrix.Rotation(.58*(1 if name.endswith('L') else -1),4,'Y')
   rig.pose.bones[name].matrix_basis=mat
  bpy.context.view_layer.update()
 ca=scene.camera
 d=Vector((sin(az*pi/180)*cos(el*pi/180),-cos(az*pi/180)*cos(el*pi/180),sin(el*pi/180)))
 M=np.array((-d).to_track_quat('-Z','Y').to_matrix())
 dep=bpy.context.evaluated_depsgraph_get()
 p=[]
 for ob in objects:
  me=ob.evaluated_get(dep).data;out=np.empty(3*len(me.vertices),np.float32)
  me.vertices.foreach_get('co',out)
  p.append(out.reshape(-1,3))
 p=np.vstack(p);q=p@M;mi=q.min(axis=0);ma=q.max(axis=0)
 center=M@((mi+ma)*.5);ext=max((ma-mi)[:2])
 render(path,az,el,size,scale=ext*wide,center=center)
 return [a,frame,float(ext*wide),float(p[:,2].min()),float(p[:,2].max())]
reimport()
if 'all' in args:contact_sheet()
if 'quick' not in args or 'final' in args:
 ball=show_snowball()
 scene.cycles.samples=7
 settings=[
 ('glad-2',0,0,4),('glad-2',0,90,4),('glad-2',0,180,4),('idle',4,-36,6),
 ('knead',23,21,14),('throw',8,-1,6),('fall-back',11,-31,16),('fall-front',16,76,7),
 ('dizzy',13,2,5),('run',2,-31,6),('glad',6,-9,7),('sad',18,-12,1)]
 shots=[fitted('view%02d'%i,*q,size=1160 if i<4 else 890,wide=1.048) for i,q in enumerate(settings)]
 with open('tmp/views.json','w') as fp:json.dump(shots,fp)
 for i,an in enumerate(['run','walk','knead','throw','glad','carry','aim','idle']):
  ca=scene.camera;ca.data.type='PERSP';ca.data.lens=46
  pose(an,4)
  angles=180+[0,40,0,-30,0,30,25,0][i]
  render('game'+str(i),angles,31,416,center=(0,0,.67))
  ca.data.type='ORTHO'
 import subprocess,shutil
 py=shutil.which('python3') or '/opt/homebrew/bin/python3'
 print('Sheet assembly',py)
 subprocess.run([py,base+'/sheet.py'],check=True,cwd=base)
 total=sum(item[1] for item in stats)
 with open('out/notes.md','w') as fp:
  fp.write(f"""# Satsuma · sp-tiger

{total:,} triangles ({stats[0][1]:,} body, {stats[1][1]:,} team). One embedded 1024 × 1024 JPEG, quality 97, about 82% UV coverage and at least 10 px between charts. Four influences maximum. The unlit sheet shows neutral wool tinted red and a posed smile in the turnaround. The snowballs in knead and throw are sheet props at hold.R.

One closed shell after welding seams. No detached solids or rest-pose triangle crossings. The body is one continuous piece through the gold scarf keeper. The two team shells are the scarf and pompom. Shared edges have identical skin weights.

**Remaining issue**  Some poses exceed 20 mm of self-intersection. Watch the paws against the legs in knead, the raised arm against the cheek in glad, and the tucked legs in up. Leg and torso overlaps reached an estimated 8 cm in the frame scan. The shoulder narrows on extreme twists.

## Rig comparison

Read back `refs/sp-moves.glb` and `out/sp-tiger.glb`. All {len(bones)} bone names, parent links, rest transforms and inverse bind matrices match. All {len(rows)} action names, times and sampled values match exactly. Durations below are in frames at 30 fps, excluding the end sample.

| Action | Source | Tiger |
|---|---:|---:|
""")
  fp.write('\n'.join(rows)+'\n\n**Matching bones**  '+', '.join('‘'+b+'’' for b in bones)+'.\n')
  fp.write('\nRebuild with `node blender.mjs make.py`. The script also generates the sheet from a reimport of the finished GLB.\n')
