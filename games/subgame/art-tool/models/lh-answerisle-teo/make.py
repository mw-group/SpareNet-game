"""Teo, an original island gardener.

Run with node blender.mjs make.py to rebuild the GLB, contact sheet and notes.
Optional modes (one at a time) include ref, clay, pic hi, poses, test dense,
distance, sheet, game and audit. Intermediate images go into tmp/.
"""
import bpy, os, math, numpy as np, sys
from mathutils import Vector,Matrix
from math import pi,sin,cos,exp,sqrt
P=os.path.dirname(os.path.abspath(__file__))
os.chdir(P)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,P)
opt=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('cmd',sys.argv,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.fps=30
bpy.ops.import_scene.gltf(filepath=P+'/refs/teo.glb',bone_heuristic='BLENDER',guess_original_bind_pose=False)
rig=next(i for i in S.objects if i.type=='ARMATURE')
body=next(i for i in S.objects if i.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def camera():
 d=bpy.data.cameras.new('eye')
 ob=bpy.data.objects.new('eye',d);S.collection.objects.link(ob);S.camera=ob
 d.type='ORTHO'
 S.render.film_transparent=False
 S.render.engine='CYCLES'
 S.cycles.samples=3
 S.cycles.use_denoising=False
 S.view_settings.view_transform='Standard'
 S.world=bpy.data.worlds.new('cream')
 S.world.color=(.94,.89,.78)
 S.render.resolution_percentage=100
 return ob
def show(cam,w,h,angle=0,tilt=0,focus=(0,0,.83),height=1.82):
 S.render.resolution_x=w;S.render.resolution_y=h
 cam.data.ortho_scale=height*max(w/h,1.0)
 cam.rotation_euler=(pi/2-math.radians(tilt),0,math.radians(angle))
 cam.location=Vector(focus)+cam.rotation_euler.to_matrix()@Vector((0,0,5))
 bpy.context.view_layer.update()
def ref():
 print('rig',rig.name,rig.matrix_world,body.matrix_world,body.data.color_attributes.keys())
 for b in rig.data.bones:print(b.name,b.head_local,b.tail_local,b.matrix_local)
 for a in bpy.data.actions:print(a.name,a.frame_range)
 for t in rig.animation_data.nla_tracks:print('track',t.name,[s.action.name for s in t.strips])
 mat=body.data.materials[0]
 nt=mat.node_tree; nt.nodes.clear(); no=nt.nodes.new
 col=no('ShaderNodeVertexColor'); col.layer_name=body.data.color_attributes[0].name
 em=no('ShaderNodeEmission');out=no('ShaderNodeOutputMaterial')
 nt.links.new(col.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
 cam=camera()
 for i,a in enumerate([0,90,180,270,40,155]):
  show(cam,360,510,a,0 if i<4 else (10 if i==4 else 43))
  S.render.filepath=P+'/tmp/ref%d.png'%i
  bpy.ops.render.render(write_still=True)
 images=[bpy.data.images.load(P+'/tmp/ref%d.png'%i) for i in range(6)]
 out=bpy.data.images.new('teo',1080,1020,alpha=True)
 out.pixels[:]=np.vstack([np.hstack([np.array(im.pixels[:]).reshape(510,360,4) for im in images[j:j+3]]) for j in (3,0)]).flatten()
 out.filepath_raw=P+'/tmp/ref.png';out.file_format='PNG';out.save()
if 'ref' in opt:ref()
import bmesh
from mathutils.bvhtree import BVHTree
def build():
 import geo as g
 mesh=bpy.data.meshes.new('Teo')
 mesh.from_pydata(np.array(g.V)/1000,[],g.F)
 body.data=mesh
 for b in rig.data.bones:body.vertex_groups.new(name=b.name)
 for n,wt in enumerate(g.W):
  for b,w in wt.items():
   body.vertex_groups[b].add([n],w,'REPLACE')
 tags=mesh.attributes.new('patch','INT','FACE')
 tags.data.foreach_set('value',np.arange(len(g.F),dtype=np.int32))
 bm=bmesh.new();bm.from_mesh(mesh)
 assert all(e.is_manifold for e in bm.edges)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
 bm.to_mesh(mesh);bm.free();mesh.update()
 mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
 ix=np.empty(len(mesh.polygons),np.int32)
 mesh.attributes['patch'].data.foreach_get('value',ix)
 fs=[tuple(f.vertices) for f in mesh.polygons]
 def describe(i):
  return (g.C[ix[i]],g.UV[ix[i]][0])
 def diagnose(verts):
  tree=BVHTree.FromPolygons(verts,fs,all_triangles=True)
  hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fs[i])&set(fs[j])]
  print('INTERSECTIONS',len(hits),list(dict.fromkeys((describe(i),describe(j)) for i,j in hits))[:150])
  assert not hits
 diagnose([v.co for v in mesh.vertices])
 print('short',sum((mesh.vertices[e.vertices[0]].co-mesh.vertices[e.vertices[1]].co).length<.008 for e in mesh.edges))
 return ix
def flat(mat,kind='clay'):
 nt=mat.node_tree; nt.nodes.clear(); no=nt.nodes.new
 em=no('ShaderNodeEmission');out=no('ShaderNodeOutputMaterial')
 if kind=='clay':
  # Hemisphere lighting for sculpt checks
  geo=no('ShaderNodeNewGeometry');dot=no('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
  dot.inputs[1].default_value=(-.21,-.48,.78)
  nt.links.new(geo.outputs['Normal'],dot.inputs[0])
  mad=no('ShaderNodeMath');mad.operation='MULTIPLY_ADD'
  mad.inputs[1].default_value=.4;mad.inputs[2].default_value=.44
  nt.links.new(dot.outputs[1],mad.inputs[0])
  nt.links.new(mad.outputs[0],em.inputs[1])
  em.inputs[0].default_value=(1,.65,.37,1)
 else:
  tex=no('ShaderNodeTexImage');tex.image=kind
  nt.links.new(tex.outputs[0],em.inputs[0])
 nt.links.new(em.outputs[0],out.inputs[0])
def preview(name,w=480,h=730):
 cam=camera()
 S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.45,.47,1) if name=='clay' else (.96,.91,.79,1)
 show(cam,w*3,h*2,0,0,(0,0,0),3.5)
 clones=[]
 for i,(angle,tilt) in enumerate([(0,0),(90,0),(180,0),(-49,7),(137,35),(33,10)]):
  co=body.copy()
  S.collection.objects.link(co)
  co.modifiers.clear();co.parent=None
  co.matrix_world=Matrix.Translation(((i%3-1)*1.75*w/h,0,(.5-i//3)*1.75))@Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(-math.radians(angle),4,'Z')@Matrix.Translation((0,0,-.828))
  clones.append(co)
 body.hide_render=True
 S.render.filepath=P+'/tmp/'+name+'.png'
 bpy.ops.render.render(write_still=True)
 for co in clones:bpy.data.objects.remove(co,do_unlink=True)
 body.hide_render=False
if 'clay' in opt:
 ix=build()
 mat=bpy.data.materials[0];body.data.materials.append(mat);flat(mat)
 preview('clay')
def texture(ix,hi=False):
 import paint
 tex=paint.assign(body.data,ix,paint.atlas())
 rgb=paint.bake(body.data,ix,tex,2 if hi else 1)
 im=bpy.data.images.new('Teo',1024,1024,alpha=False,float_buffer=True)
 pix=np.ones((1024,1024,4),np.float32)
 pix[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 im.pixels.foreach_set(pix.ravel());im.update()
 S.view_settings.view_transform='Standard'
 S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=99
 im.save_render(P+'/tmp/teo.jpg',scene=S)
 S.render.image_settings.file_format='PNG'
 mat=bpy.data.materials['wax']
 body.data.materials.append(mat)
 flat(mat,bpy.data.images.load(P+'/tmp/teo.jpg'))
if 'pic' in opt:
 ix=build();texture(ix,'hi' in opt);preview('color')
def set_motion(action,time):
 rig.data.pose_position='POSE'
 ad=rig.animation_data
 ad.use_nla=False
 ad.action=None
 for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 ad.action=bpy.data.actions[action]
 if len(ad.action.slots):ad.action_slot=ad.action.slots[0]
 f=time*S.render.fps
 S.frame_set(int(f),subframe=f-int(f))
 bpy.context.view_layer.update()
def check(ix):
 import geo as g
 from collections import Counter
 from package_glb import read,block
 j,b=read('refs/teo.glb')
 groups=[(g.C[i],g.UV[i][0]) for i in ix]
 fs=[tuple(p.vertices) for p in body.data.polygons]
 dg=bpy.context.evaluated_depsgraph_get()
 for a in j['animations']:
  name=a['name']
  tm=sorted(set(t for s in a['samplers'] for t in np.frombuffer(block(j,b,j['accessors'][s['input']]['bufferView']),dtype='<f4')))
  if "dense" in opt:tm=np.linspace(0,max(tm),int(max(tm)*60)+2)
  worst=0
  vals=[]
  for t in tm:
   set_motion(name,float(t))
   vs=[v.co[:] for v in body.evaluated_get(dg).data.vertices]
   tree=BVHTree.FromPolygons(vs,fs,all_triangles=True)
   hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(fs[i])&set(fs[j])]
   vals.append(len(hits))
   if len(hits)>=worst:
    worst=len(hits);wtime=t
    stats=Counter(tuple(sorted((groups[i][0],groups[j][0]))) for i,j in hits)
    details=sorted(set(tuple(sorted((groups[i],groups[j]))) for i,j in hits))
  print(name,'hits',min(vals),worst,'at',round(float(wtime),3),'stats',stats,details[:8])
if 'test' in opt:
 ix=build()
 check(ix)
def snap(action,t):
 if action:set_motion(action,t)
 else:rig.data.pose_position='REST'
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 co=body.copy()
 co.data=bpy.data.meshes.new_from_object(body.evaluated_get(dg))
 S.collection.objects.link(co)
 co.parent=None;co.modifiers.clear()
 return co
def motionpreview():
 cam=camera()
 S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.96,.91,.79,1)
 show(cam,1600,1560,0,0,(0,0,0),5.7)
 for i,(act,t,theta,tilt) in enumerate([('walk',.21,150,32),('wave',.79,0,0),('wave',.79,112,0),('cheer',1.29,0,0),('pick',.46,37,6),('pick',.46,105,0),('fish',1.45,-35,9),('fish',1.45,90,0),('sit',1.7,0,0),('sit',1.7,89,0),('work',1.04,35,0),('talk',1.4,0,0)]):
  co=snap(act,t)
  co.matrix_world=Matrix.Translation(((i%4-1.5)*1.9*400/520,0,(1-i//4)*1.9))@Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(-math.radians(theta),4,'Z')@Matrix.Translation((0,0,-(.7 if act in ['sit','pick'] else .9)))
 body.hide_render=True
 S.render.filepath=P+'/tmp/motion.png'
 bpy.ops.render.render(write_still=True)
if 'poses' in opt:
 ix=build();texture(ix);motionpreview()
def reload_file():
 global rig,body
 import package_glb as glb
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for db in [bpy.data.actions,bpy.data.materials,bpy.data.images,bpy.data.meshes,bpy.data.armatures]:
  for item in list(db):
   if item.name not in ['Render Result','Viewer Node']:db.remove(item)
 bpy.ops.import_scene.gltf(filepath=P+'/'+glb.dst,bone_heuristic='BLENDER',guess_original_bind_pose=False)
 rig=next(i for i in S.objects if i.type=='ARMATURE')
 body=next(i for i in S.objects if i.type=='MESH')
 rig.data.pose_position='REST'
 bpy.context.view_layer.update()
 assert set(bpy.data.actions.keys())==set(a['name'] for a in glb.read(glb.src)[0]['animations'])
 mat=body.data.materials[0]
 img=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
 assert tuple(img.size)==(1024,1024)
 flat(mat,img)
def sheet():
 cam=camera()
 cam.data.clip_end=120;cam.data.clip_start=.01
 # The whole plate is arranged in one orthographic render.
 W,H=1600,1110
 ppm=355
 show(cam,W,H,0,0,(0,0,0),H/ppm)
 S.cycles.samples=32
 shadows=[]
 def place(action,t,angle,tilt,x,baseline,px,maxh=2000,maxw=400):
  model=snap(action,t)
  mat=Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(-math.radians(angle),4,'Z')
  vs=np.array([mat@v.co for v in model.data.vertices])
  lo,hi=vs.min(0),vs.max(0)
  scale=min(px,maxh/(hi[2]-lo[2]),maxw/(hi[0]-lo[0]))
  bx=(lo[0]+hi[0])*.5
  cx=(x-W/2-bx*scale)/ppm
  cz=(H/2-baseline-lo[2]*scale)/ppm
  model.matrix_world=Matrix.Translation((cx,0,cz))@Matrix.Scale(scale/ppm,4)@mat
  shadows.append((x,baseline,scale*.376,scale*.027,.185 if not action else .156))
  print('slot',action,angle,round(scale),round(x),round(baseline-(hi[2]-lo[2])*scale))
 for i,angle in enumerate((0,90,180,-39)):
  place(None,0,angle,0 if i<3 else 3,[206,599,997,1392][i],646,361,605,378)
 clips=[('walk',.213,149,33),('wave',.66,-19,4),('fish',1.46,34,5),('pick',.457,-40,0),('sit',1.7,-29,7),('cheer',1.29,9,4)]
 for i,(a,t,yaw,elev) in enumerate(clips):
  x=(i+.5)*W/6
  place(a,t,yaw,elev,x,1041-(5 if i==5 else 0),182,307,242)
 body.hide_render=True
 # A subtly warm upper band and cool lower band as on the family sheet.
 zz,xx=np.mgrid[0:H,0:W].astype(np.float32)
 yy=H-zz
 bg=np.ones((H,W,4),np.float32)
 color=bg[:,:,:3]
 top=(yy<686)
 color[:]=np.where(top[:,:,None],[254,250,240],[225,241,233])
 def ramp(t,c):return t[:,:,None]*np.array(c,dtype=np.float32)
 color-=ramp((yy/686)**1.5*top,[3,7,17])
 color-=ramp(((yy-686)/424)*(~top),[4,5,12])
 for x,base,w,h,amt in shadows:
  d=((xx-x)/w)**2+((yy-base)/h)**2
  color-=ramp((np.exp(-d)+.21*np.exp(-d*.21))*amt,[159,172,160])
 color+=np.random.default_rng(717).normal(0,1.12,(H,W,1))
 color[:]=np.maximum(0,(color/255+.055)/1.055)**2.4
 plane=bpy.data.images.new('Backdrop',W,H,alpha=False,float_buffer=True)
 plane.pixels.foreach_set(bg.ravel());plane.update()
 bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.5,0),rotation=(pi/2,0,0))
 card=bpy.context.object
 card.scale=((W+2)/ppm,(H+2)/ppm,1)
 cardmat=bpy.data.materials.new('Paper')
 flat(cardmat,plane);card.data.materials.append(cardmat)
 ink=bpy.data.materials.new('Ink')
 nt=ink.node_tree;no=nt.nodes.new
 em=no('ShaderNodeEmission');em.inputs[0].default_value=(.043,.104,.089,1)
 nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
 for i,(name,*_) in enumerate(clips):
  curve=bpy.data.curves.new(name,'FONT')
  curve.align_x='CENTER';curve.align_y='CENTER';curve.body=name.upper()
  curve.space_character=1.29;curve.size=27/ppm
  label=bpy.data.objects.new(name,curve);S.collection.objects.link(label)
  label.rotation_euler.x=pi/2;label.location=(((i+.5)*W/6-W/2)/ppm,0,(H/2-1071)/ppm)
  curve.materials.append(ink)
 S.render.filepath=P+'/out/sheet.png';S.render.image_settings.file_format='PNG'
 bpy.ops.render.render(write_still=True)
if 'sheet' in opt:reload_file();sheet()
def distances(ix):
 import geo as g
 # exact separation of same-facing disjoint triangles via vertex-face and
 # edge-edge pairs, pruning with expanded triangle bounding boxes
 fs=np.array([p.vertices[:] for p in body.data.polygons])
 pts=np.array(g.V)[fs]
 lo,hi=pts.min(1),pts.max(1)
 norm=np.array([p.normal[:] for p in body.data.polygons])
 order=np.argsort(lo[:,2])
 pairs=[]
 for m,i in enumerate(order):
  cand=order[m+1:np.searchsorted(lo[order,2],hi[i,2]+4)]
  cand=cand[np.all((lo[cand,:2]<hi[i,:2]+4)&(hi[cand,:2]>lo[i,:2]-4),axis=1)]
  cand=cand[(norm[cand]@norm[i])>0]
  cand=cand[~(fs[cand,:,None]==fs[i]).any((1,2))]
  pairs.extend((i,j) for j in cand)
 a,b=np.array(pairs).T
 def dot(x,y):return np.einsum('ij,ij->i',x,y)
 def gap(x):return dot(x,x)
 best=np.ones(len(a))*1.e5
 for p,q in [(pts[a],pts[b]),(pts[b],pts[a])]:
  for i in range(3):
   r=p[:,i];u=p[:,(i+1)%3]-r
   plane=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
   plane/=np.linalg.norm(plane,axis=1)[:,None]
   on=np.ones(len(a),bool)
   for j in range(3):
    d=q[:,j]-r;v=q[:,(j+1)%3]-q[:,j]
    on &= dot(np.cross(v,-d),plane)>=0
    t=np.clip(-dot(v,d)/gap(v),0,1)
    best=np.minimum(best,gap(d+t[:,None]*v))
    n=np.cross(u,v);f=gap(n).clip(1.e-16)
    w=dot(np.cross(d,v),n)/f;z=dot(np.cross(d,u),n)/f
    valid=(w>=0)&(w<=1)&(z>=0)&(z<=1)
    best=np.minimum(best,np.where(valid,gap(d+v*z[:,None]-u*w[:,None]),1.e6))
   best=np.minimum(best,np.where(on,dot(plane,q[:,0]-r)**2,1.e6))
 hits=np.argsort(best)[:np.count_nonzero(best<16)]
 print('near pairs',len(hits),[(g.C[ix[a[i]]],g.UV[ix[a[i]]][0],g.C[ix[b[i]]],g.UV[ix[b[i]]][0],round(sqrt(best[i]),3),round(float(np.dot(norm[a[i]],norm[b[i]])),2)) for i in hits[:20]])
 return len(hits)
if 'distance' in opt:distances(build())
def gameplay():
 cam=camera()
 cam.data.type='PERSP'
 S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.44,.66,.43,1)
 S.cycles.samples=5
 for i,(dist,act,t,angle,tilt,fov) in enumerate([(2.5,'talk',1.08,-14,3,36),(6,'walk',.37,176,43,45),(9,'stand',.5,-156,51,45)]):
  show(cam,500,750,angle,tilt,(0,0,.9))
  cam.data.angle=math.radians(fov)
  cam.location=Vector((0,0,.9))+cam.rotation_euler.to_matrix()@Vector((0,0,dist))
  set_motion(act,t)
  S.render.filepath=P+'/tmp/distance%d.png'%i
  bpy.ops.render.render(write_still=True)
if 'game' in opt:
 reload_file();gameplay()
if 'audit' in opt:
 import package_glb as glb
 glb.notes()

def deliver():
 import package_glb as glb
 ix=build()
 assert distances(ix)==0
 texture(ix,True)
 glb.pack(body)
 reload_file()
 sheet()
 glb.notes()
if not opt or 'output' in opt:deliver()
