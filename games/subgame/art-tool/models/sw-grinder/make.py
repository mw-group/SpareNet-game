"""Rebuild with node blender.mjs make.py"""
import os,sys,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.getcwd())
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
from sculpt import *
from atlas import *
from collections import Counter
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='FLAT'
scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_specular_highlight=False
scene.display.shading.show_object_outline=False
scene.display.shading.show_shadows=False
scene.render.film_transparent=True
scene.display.render_aa='8'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
B=np.array([1,-1,1])
def topology(m):
 data=bpy.data.meshes.new(m.name);m.me=data
 data.from_pydata(np.array(m.V)*B/1000,[],m.F)
 bm=bmesh.new();bm.from_mesh(data)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.normal_update()
 bm.to_mesh(data);bm.free();data.update()
 m.N=np.array([p.normal[:] for p in data.vertices])*B
 m.actual=np.array([f.vertices[:] for f in data.polygons])
 m.idx=np.array([[list(raw).index(v) for v in f] for raw,f in zip(m.F,m.actual)])
 obj=bpy.data.objects.new(m.name,data);m.obj=obj
 scene.collection.objects.link(obj)
 layer=data.uv_layers.new(name='Paper')
 uv=m.UV[np.arange(len(m.F))[:,None],m.idx,:].reshape(-1,2)
 layer.data.foreach_set('uv',(uv/1024).ravel().astype('f'))
 for p in data.polygons:p.use_smooth=True
def tree(m,points=None):
 return BVHTree.FromPolygons(np.array(m.V if points is None else points).tolist(),m.F,all_triangles=True)
def creases(models):
 body=models[0]
 for m in models:
  t=tree(m)
  hits=[(i,j) for i,j in t.overlap(t) if i<j and not set(m.F[i])&set(m.F[j])]
  if hits:print(m.name,'overlap',len(hits),Counter((m.tags[i],m.tags[j]) for i,j in hits).most_common(18))
  if m!=body:print(m.name,'touching body',Counter((body.tags[i],m.tags[j]) for i,j in tree(body).overlap(t)).most_common(12))
  occ=[];rays=[Vector([cos(i*2.4)*sqrt(1-a*a),sin(i*2.4)*sqrt(1-a*a),a]) for i,a in enumerate(np.linspace(-.987,.987,64))]
  for p,n in zip(m.V,m.N):
   pt=Vector(p)+Vector(n)*3;acc=w=0
   for d in rays:
    q=d.dot(Vector(n))
    if q<=0:continue
    w+=q
    h=t.ray_cast(pt,d,186)[3]
    if h is not None:acc+=q*(1-h/186)
   occ.append(acc/max(.1,w))
  m.occ=np.array(occ)
def material(maps):
 path=os.path.abspath('tmp/ink.jpg')
 if maps is not None:
  img=bpy.data.images.new('Ink',width=1024,height=1024,alpha=False)
  pixels=np.ones((1024,1024,4),'f')
  pixels[:,:,:3]=maps[:,:,None]/255
  img.pixels.foreach_set(pixels.ravel())
  img.filepath_raw=path;img.file_format='JPEG';img.save(quality=98)
 mat=bpy.data.materials.new('Hone')
 mat.use_nodes=True
 ns=mat.node_tree.nodes
 tx=ns.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(path);ns.active=tx
 mat.node_tree.links.new(tx.outputs[0],ns.get('Principled BSDF').inputs['Base Color'])
 for m in models:m.me.materials.append(mat)
def screen():
 camera=bpy.data.cameras.new('Studies');cam=bpy.data.objects.new('Studies',camera);scene.collection.objects.link(cam);scene.camera=cam
def render(label,angle=0,pitch=8,size=1.65,target=(0,.16,.68),w=600,h=600,dist=0):
 cam=scene.camera
 d=radians(angle);t=radians(pitch)
 vec=Vector((sin(d)*cos(t),-cos(d)*cos(t),sin(t)))
 cam.location=Vector(np.array(target)*B)+vec*(dist or 6)
 cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
 cam.data.type='PERSP' if dist else 'ORTHO'
 if dist:cam.data.lens=36*dist/size
 else:cam.data.ortho_scale=size
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.filepath=os.path.abspath('tmp/'+label+'.png')
 bpy.ops.render.render(write_still=True)
models=build();map_uv(models)
from finish import polish
polish(models[0])
for m in models:topology(m)
creases(models)
material(None if 'quick' in args else paint(models))
models[-1].obj.hide_render=True
screen()
render('front',0,12)
render('side',-90,6)
render('back',180,7)
render('detail',-22,1,.54,(-.037,.303,1.063))
render('play',-11,21,1.74,(.02,.2,.666),700,700,2.5)
from publish import *
deproject(models)
def pose(clip,t):
 points=deform(models,motion(clip,t)[0])
 for m,p in zip(models,points):
  m.me.vertices.foreach_set('co',(p*B*.001).astype('f').ravel());m.me.update()
 models[-1].obj.hide_render=clip!='gives'
 return points
if 'poses' in args:
 for n,t in [('stay',150),('talk',62),('flinch',12),('gives',36),('gives',17),('stay2',21),('talk2',65)]:
  p=pose(n,t);render(n+str(t),-14,16,1.83,(.03,.26,.666),500,500)
  if n=='gives' and t==36:render('offer',81,5,1.86,(.03,.26,.666),500,500)
if 'quick' not in args:
 from notes import notes
 publish(models)
 notes(models)
if 'audit' in args:
 from audit import scan
 scan(models)
if "report" in args:
 from audit import report
 report(models)
if 'large' in args:
 for n,t in [('talk',0),('talk2',64),('stay2',0),('gives',36),('flinch',12)]:
  pose(n,t);render('hands'+n,12,41,1.03,(0,.484,.666),680,680)
if 'probes' in args:
 m=models[0]
 for n,t in [('gives',26),('stay',140),('stay',150),('stay',173),('stay2',0),('flinch',12),('talk2',0),('gives',36)]:
  p,K,_,_,_=pose(n,t)
  tree0=tree(m,p)
  h=[(i,j) for i,j in tree0.overlap(tree0) if i<j and not set(m.F[i])&set(m.F[j])]
  print(n,t,'steel',[ (m.tags[i],j) for i,j in tree0.overlap(tree(models[1],K))][:16])
  for key in set((m.tags[i],m.tags[j]) for i,j in h):
   if (key[0].startswith(('face','bun','knot','endknot','trunk')) or key[1]=='knot'):continue
   a,b=[(i,j) for i,j in h if (m.tags[i],m.tags[j])==key][0]
   print(key,[(m.tex[f].mean(0).round(2).tolist(),p[list(m.F[f])].mean(0).round().astype(int).tolist()) for f in [a,b]])
if 'measure' in args:
 for n,t in [('talk',0),('stay2',0),('stay2',22),('gives',36),('talk2',70),('stay',151),('flinch',12)]:
  p,K,S,D,H=pose(n,t);m=models[0]
  print(n,t)
  for j,points,tags in [(2,S,['digitL0','digitL1','digitL2','digitL3','handL','thumbL']),(1,K,['digitL0','digitL1','digitL2','thumbR','digitR1','handR']),(4,H,['handL','digitL0','digitL1'])]:
   tp=tree(models[j],points)
   print(j,[(tag,round(min(tp.find_nearest(p[i])[3] for f,q in zip(m.F,m.tags) if q==tag for i in f),2)) for tag in tags])
  tp=tree(m,p);print('self',Counter([(m.tags[i],m.tags[j]) for i,j in tp.overlap(tp) if i<j and not set(m.F[i])&set(m.F[j])]))
 for m in models:
  ta=tree(m,m.bind[:,:3])
  print('bind hits',m.name,Counter([(m.tags[i],m.tags[j]) for i,j in ta.overlap(ta) if i<j and not set(m.F[i])&set(m.F[j])]).most_common(20))
if 'sheet' in args or not set(args)-{'--'}:
 from sheet import sheet
 sheet(sum(len(m.F) for m in models))

if 'verify' in args:
 from verify import verify
 verify()
