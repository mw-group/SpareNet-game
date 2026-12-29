import os,sys,bpy
D=os.path.dirname(os.path.abspath(__file__))
os.chdir(D);sys.path.insert(0,D)
os.makedirs("out",exist_ok=True);os.makedirs("tmp",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'all'
import numpy as np,math,pickle
from mathutils import Vector,Matrix
from sculpt import design,unit
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
def import_rig(fname='refs/cv-moves.glb'):
 clear()
 bpy.ops.import_scene.gltf(filepath=D+'/'+fname)
 rig=next(x for x in bpy.context.scene.objects if x.type=='ARMATURE')
 if fname.startswith('refs'):
  for x in list(bpy.context.scene.objects):
   if x!=rig:bpy.data.objects.remove(x,do_unlink=True)
 return rig
def dummy(name):
 mat=bpy.data.materials.new(name)
 col=dict(vest='9e4830',trim='653c2d',flap='a25840',binding='74392a',wool='493629',scarf='625045',rope='cb9148',tie='885638',brass='dba555',lock='44403a',skin='cb926f',digit='d59977',palm='ca9069',thumb='c28867',portrait='af7b5d',ear='b77b59',boots='906540',lace='38291c').get(name,'604833')
 mat.diffuse_color=[(i/255.)**2.2 for i in bytes.fromhex(col)]+[1]
 return mat
def make(patches,rig,show=False):
 pts=[];faces=[];inds=[];w=[];uv=[];lk={}
 for g in patches:
  P=g['p']; ids=np.zeros(P.shape[:2],int)-1
  for j,i in np.argwhere(g['cut']):
   f=[];coords=[]
   for y,x in [(j,i),(j,i+1),(j+1,i+1),(j+1,i)]:
    p=P[y,x]
    k=tuple(np.round(p,4))
    if k not in lk:
     lk[k]=len(pts)
     pts.append(p*.001)
     weights=g['wt'](*p)
     W=sorted(weights.items(),key=lambda i:-i[1])[:4]
     w.append([(n,a/sum(v for b,v in W)) for n,a in W])
    v=lk[k];ids[y,x]=v
    if v not in f:
     f.append(v)
     if 'uv' in g:coords.append(g['uv'][y,x])
   if len(f)<3:continue
   if g['flip']:f.reverse();coords.reverse()
   faces.append(f);uv.extend(coords);inds.append(g['name'] if show else g['mat'])
  g['ids']=ids
 m=bpy.data.meshes.new('body')
 m.from_pydata(pts,[],faces);m.update()
 obj=bpy.data.objects.new('body',m);bpy.context.collection.objects.link(obj)
 if show:
  names=sorted(set(inds))
  for name in names:m.materials.append(dummy(name))
  inds=[names.index(i) for i in inds]
 else:
  m.materials.append(bpy.data.materials.new('body'))
  m.materials.append(bpy.data.materials.new('head'))
 m.polygons.foreach_set('material_index',np.array(inds,np.int32))
 if uv:m.uv_layers.new(name='UV').data.foreach_set('uv',np.array(uv,np.float32).ravel())
 m.shade_smooth()
 for bone in rig.data.bones:obj.vertex_groups.new(name=bone.name)
 for i,ws in enumerate(w):
  for name,v in ws:obj.vertex_groups[name].add([i],float(v),'REPLACE')
 mod=obj.modifiers.new('Bind','ARMATURE');mod.object=rig
 bpy.context.view_layer.objects.active=obj;obj.select_set(True)
 print(len(m.vertices),'points',len(m.loop_triangles),'triangles',flush=True)
 return obj
def camera():
 sc=bpy.context.scene;cam=bpy.data.cameras.new('Review');cam.type='ORTHO'
 ob=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(ob);sc.camera=ob
 return ob
def frame(ob,yaw=0,elev=0,center=(0,0,.89),size=1.91):
 a,b=map(math.radians,(yaw,elev));v=Vector([math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)])
 ob.location=Vector(center)+v*6
 ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();ob.data.ortho_scale=size
def render(path,W,H):
 sc=bpy.context.scene;sc.render.resolution_percentage=100
 sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='PNG'
 sc.render.filepath=D+'/tmp/'+path+'.png'
 bpy.ops.render.render(write_still=True)
def clay():
 rig=import_rig();obj=make(design(),rig,True)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
 sc.view_settings.view_transform='Standard'
 cam=camera()
 s=sc.display.shading;s.light='STUDIO';s.color_type='MATERIAL';s.show_cavity=True;s.cavity_type='BOTH';s.show_object_outline=False
 for i,ang in enumerate([0,90,180,40]):
  frame(cam,ang);render('shape'+str(i),500,1000)
if mode=='clay':clay()
from surface import layout,sculpt,differential
from mathutils.bvhtree import BVHTree
def bake(G):
 vs=[];fs=[];ofs=0
 for g in G:
  Q=g['high'];H,W,_=Q.shape
  vs.append(Q.reshape(-1,3))
  base=(np.arange(H*W).reshape(H,W)[:-1,:-1][g['mask']]+ofs)[:,None]
  fs.extend([base+np.array([0,1,W+1]),base+np.array([0,W+1,W])])
  ofs+=H*W
 print('casting high surface',ofs,flush=True)
 tree=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),all_triangles=True)
 count=32
 a=np.arange(count)*2.39996323;z=np.sqrt((np.arange(count)+.5)/count)
 r=np.sqrt(1-z*z);rays=np.array([r*np.cos(a),r*np.sin(a),z]).T
 for g in G:
  P=g['high'][::2,::2];N=g['normal'][::2,::2]
  U=unit(np.cross(N,[.61,.41,.67]));V=np.cross(N,U)
  T=np.stack([U,V,N],axis=-2)
  A=np.zeros(P.shape[:2])
  for j,row in enumerate(P):
   for i,(p,dirs) in enumerate(zip(row+N[j]*.86,(rays@T[j]).tolist())):
    cast=tree.ray_cast;orig=p.tolist()
    k=0
    for d in dirs:
     dist=cast(orig,d,116)[3]
     if dist is not None:k+=(1-dist/116)**1.9
    A[j,i]=1-k/count
  if g['wrap']:A[:,0]=A[:,-1]=(A[:,0]+A[:,-1])*.5
  g['ao']=A
  N=g['normal'];P=g['high']
  v,u=np.gradient(P,axis=(0,1))
  a,b=np.gradient(N,axis=(0,1))
  cv=(a*unit(v)+b*unit(u)).sum(2)
  g['curve']=np.clip(cv,-.8,.8)
  print(g['name'],round(A.mean(),3),round(cv.mean(),3))
def serialize(o,stem):
 m=o.data;m.calc_loop_triangles();m.calc_tangents()
 out=[]
 bones=[v.name for v in o.vertex_groups]
 for mat in (0,1):
  cache={};points=[];triangles=[]
  for tri in m.loop_triangles:
   if tri.material_index!=mat:continue
   face=[]
   for i in tri.loops:
    l=m.loops[i];v=m.vertices[l.vertex_index]
    u,w=m.uv_layers.active.data[i].uv
    key=(v.index,u,w,l.bitangent_sign)
    if key not in cache:
     groups=sorted([(bones[q.group],q.weight) for q in v.groups if q.weight>.00001],key=lambda it:-it[1])[:4] or [('hips',1)]
     t=l.tangent;n=l.normal
     if t.length<.1:t=n.orthogonal().normalized()
     cache[key]=len(points)
     points.append((tuple(v.co),tuple(n),(u,1-w),tuple(t)+(l.bitangent_sign,),groups))
    face.append(cache[key])
   triangles.append(face)
  out.append((points,triangles))
 print(stem,[(len(p),len(f)) for p,f in out])
 pickle.dump(out,open('tmp/'+stem+'.mesh','wb'))
def build():
 rig=import_rig()
 G=design();layout(G);sculpt(G)
 bake(G)
 # low control cages have the same seams as their sculpted patches
 o=make(G,rig)
 m=o.data
 normals=np.array([tuple(v.normal) for v in m.vertices])
 for g in G:
  g['ln']=normals[g['ids']];del g['wt']
 pickle.dump(G,open('tmp/bake.bin','wb'),protocol=5)
 finish_mesh(o)
def finish_mesh(o):
 m=o.data
 serialize(o,'main')
 o.modifiers.clear()
 # reduce the continuous, already welded mesh while keeping UV boundaries
 mod=o.modifiers.new('Game distance','DECIMATE')
 mod.ratio=8950/len(m.loop_triangles);mod.use_collapse_triangulate=True
 bpy.ops.object.modifier_apply(modifier=mod.name)
 serialize(o,'far')
if mode in ('build','all'):build()
def review(far=False):
 rig=import_rig('out/cv-rob-3'+('-far' if far else '')+'.glb')
 rig.data.pose_position='REST';ob=next(x for x in bpy.context.scene.objects if x.type=='MESH')
 print('dims',ob.dimensions,rig.pose.bones['root'].scale,rig.data.bones['head'].head_local)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 cam=camera()
 s=sc.display.shading;s.light='FLAT';s.color_type='TEXTURE';s.show_cavity=False;s.show_object_outline=False
 for m in ob.data.materials:
  n=m.node_tree.nodes
  n.active=next(x for x in n if x.type=='TEX_IMAGE' and 'color' in x.image.name)
 for i,ang in enumerate([0,90,180,-38]+([] if far else [0,65,130])):
  if i<4:frame(cam,ang,0,(0,0,.944),2.04);render(('far' if far else 'flat')+str(i),300 if far else 500,600 if far else 1000)
  else:frame(cam,ang,0,(0,-.02,1.74 if ob.dimensions.z>1.84 else 1.63),.43);render('flat'+str(i),690,690)
if mode=='review':review();review(True)
def rest(rig):
 # root scale is part of the asset and remains active in the presentation pose
 rig.animation_data_clear()
 for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
 rig.pose.bones['root'].scale=[1.9/1.78]*3
 bpy.context.view_layer.update()
def action(rig,a,moment):
 rig.animation_data_create()
 rig.animation_data.action=a
 rig.animation_data.action_slot=a.slots[0]
 f=a.frame_range[1]*moment
 bpy.context.scene.frame_set(int(f),subframe=f-int(f))
def studio():
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True
 sc.render.film_transparent=True
 sc.world=bpy.data.worlds.new('Shaded studio')
 sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.32,.355,.412,1)
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 def area(x,y,z,W,D,col):
  L=bpy.data.lights.new('soft','AREA');L.energy=W;L.shape='DISK';L.size=D;L.color=col
  ob=bpy.data.objects.new('soft',L);sc.collection.objects.link(ob)
  ob.location=(x,y,z);ob.rotation_euler=(Vector([0,0,1.23])-ob.location).to_track_quat('-Z','Y').to_euler()
 area(-2.2,-3.1,4.6,231,2.3,(1,.83,.69));area(2,-2,2.2,68,2.35,(.79,.89,1))
 area(1.7,1.8,3.1,290,2.4,(1,.89,.73));area(-2,2,1.4,127,2.1,(.72,.82,1))
def sample():
 rig=import_rig('out/cv-rob-3.glb');rest(rig)
 cam=camera();studio()
 frame(cam,0,0,(0,0,.96),2.08);render('soft',604,1270)
 frame(cam,-30,0,(0,-.045,1.744),.46);render('head',745,745)
 for name in ['rifle-hold','rifle-fire','rifle-reload','stand-1','run-f','crouch-f']:
  action(rig,bpy.data.actions[name],.4)
  b=rig.pose.bones;inv=b['hold.R'].matrix.inverted()
  print(name,b['hold.R'].matrix,[(n,tuple(round(x,3) for x in (inv@b[n].head))) for n in ['arm1.R','hand.R','hand.L','hold.L','head']])
if mode=='sample':sample()
import poses
if mode=='check':poses.checks(import_rig,camera,action,frame,render)
def external(name,*argv):
 import subprocess
 env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
 for key in ('PYTHONHOME','PYTHONPATH'):env.pop(key,None)
 subprocess.run(['/opt/homebrew/bin/python3',name+'.py',*argv],cwd=D,env=env,check=True)
if mode in ('all','maps'):
 external('paint')
 external('package')
def test_clearance():
 import json
 rig=import_rig();rest(rig)
 G=design();ob=make(G,rig,True)
 labels=[mat.name.split('.')[0] for mat in ob.data.materials]
 parts='seat boots tread pants vest binding skin palm digit thumb scarf portrait wool'.split()
 armfaces=[[],[],[]]
 for tri in ob.data.loop_triangles:
  nm=labels[tri.material_index]
  if nm not in parts:continue
  j=(1 if tri.center.x<0 else 2) if nm in ('skin','palm','digit','thumb') else 0
  armfaces[j].append(tuple(tri.vertices))
 for g in G:
  if g['name']=='skin':
   ids=g['ids'][0]
   for i in range(1,len(ids)-2):
    tri=(int(ids[0]),int(ids[i]),int(ids[i+1]))
    if g['flip']:tri=tri[::-1]
    armfaces[0].append(tri);armfaces[2 if g['flip'] else 1].append(tri[::-1])
 rope=np.concatenate([g['ids'][:-1,:-1].ravel() for g in G if g['name']=='rope'])
 history=[];starts=None
 for a in [None]+sorted(bpy.data.actions,key=lambda a:a.name):
  if mode=='probe' and (not a or a.name not in ['stand-2','out-back','out-crouch','out-side','out-front']):continue
  for f in ([0] if not a or not a.frame_range[1] else np.linspace(0.,1.,9)):
   if a:action(rig,a,f)
   deps=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(deps)
   P=np.empty(len(ob.data.vertices)*3,np.float32);ev.data.vertices.foreach_get('co',P);P=P.reshape(-1,3)*1000
   # close each armhole for isolated signed distance queries, so occluded
   # strap segments cannot be misclassified by a crossing forearm
   vals=[];coords=P.tolist()
   for bodypart,faceidx in enumerate(armfaces):
    tree=BVHTree.FromPolygons(coords,faceidx,all_triangles=True)
    dist=[]
    for v in P[rope].tolist():
     q,n,i,d=tree.find_nearest(v,64)
     if not q:dist.append(64);continue
     if d>5:
      neg=0
      for dr in [(0.263,-.865,.427),(-.328,.865,.146),(.632,.132,.726)]:
       q1,n1,ii,dd=tree.ray_cast(v,dr)
       if q1 and n1.dot(Vector(dr))>0:neg+=1
      dist.append(-d if neg>=2 else d)
     else:dist.append(d if (Vector(v)-q).dot(n)>0 else -d)
    dist=np.array(dist).reshape(5,63,8);vals.append(dist)
    if dist.min()<-18:
     key=np.unravel_index(dist.argmin(),dist.shape)
     v=P[rope[dist.argmin()]]
     q,n,ind,dd=tree.find_nearest(v.tolist())
     def vector(vi):
      M=Matrix().to_3x3()*0
      for q in ob.data.vertices[vi].groups:
       bone=rig.pose.bones[ob.vertex_groups[q.group].name]
       M+=(bone.matrix@bone.bone.matrix_local.inverted()).to_3x3()*q.weight
      return tuple(round(x,2) for x in (M.transposed()@n))
     print('CORRECT',a.name,f,'rope',vector(rope[dist.argmin()]),'arm',vector(faceidx[ind][0]))
     print('vest-fit',a.name if a else 'rest',f,tuple(map(int,key)),int(dist.min()),bodypart,'body',np.round(np.array(ob.data.vertices[faceidx[ind][0]].co)*1000).astype(int),'restRope',np.round(np.array(ob.data.vertices[rope[dist.argmin()]].co)*1000).astype(int))
   dist=np.min(vals,axis=0)
   if a==None:
    print('REST',np.round(dist.min((0,2)),1))
    print('near strand',np.round(dist.min(2),1))
   history.append((a.name if a else 'rest',f,dist))
 D=np.stack([x[2] for x in history])
 print('WORST',[(history[i][0],history[i][1],round(float(D[i].min()),1),np.unravel_index(D[i].argmin(),D.shape[1:])) for i in D.min((1,2,3)).argsort()[:9]])
 print('low across all poses',np.round(D.min((0,3)),1))
 print('samples',len(history),'worst signed',D.min())
 np.save('tmp/'+mode+'-test.npy' if mode=='probe' else 'tmp/clearance.npy',D)
if mode in ('clearance','probe'):test_clearance()
if mode=='stretch':
 rig=import_rig();rest(rig);ob=make(design(),rig,True)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard';s=sc.display.shading;s.light='STUDIO';s.color_type='MATERIAL';s.show_cavity=True;s.cavity_type='WORLD';s.show_object_outline=False
 cam=camera();prop=poses.rifle()
 for i,(title,a) in enumerate([('rifle-hold',60),('stand-2',63),('out-crouch',45),('rifle-reload',35),('work',48)]):
  action(rig,bpy.data.actions[title],.5);poses.fitting(rig,prop);frame(cam,a,5);poses.fit(cam,[ob],a,5,.77)
  render('stretch'+str(i),526,684)
def final_sheet():
 rig=import_rig('out/cv-rob-3.glb');rest(rig);cam=camera()
 sc=bpy.context.scene;ob=next(x for x in sc.objects if x.type=='MESH')
 studio()
 sc.cycles.samples=13
 for k in ['studio','albedo']:
  if k=='albedo':
   sc.render.engine='BLENDER_WORKBENCH'
   sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
   s=sc.display.shading;s.light='FLAT';s.color_type='TEXTURE';s.show_cavity=False;s.show_object_outline=False
   for m in ob.data.materials:
    n=m.node_tree.nodes;n.active=next(x for x in n if x.type=='TEX_IMAGE' and 'color' in x.image.name)
  for j,a in enumerate([0,90,180,-40,-24]):
   if j<4:
    frame(cam,a,1.25,(0,-.029 if j==1 else 0,.944),2.107)
    render(k+str(j),513,1200)
   else:
    frame(cam,a,2.5,(0,-.055,1.668),.632)
    render(k+'4',612,1200)
 render_motion(rig,cam,ob)
def render_motion(rig,cam,ob):
 sc=bpy.context.scene
 prop=poses.rifle()
 sc.render.engine='CYCLES';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.cycles.samples=8
 for i,(na,progress,yaw,el) in enumerate([('run-f',.18,-53,2),('crouch-f',.4,62,5),('rifle-fire',.32,-61,4),('rifle-reload',.52,29,8),('work',.42,-55,7),('out-back',.47,-58,14),('glad',.27,-15,3),('stand-1',.59,-32,4)]):
  action(rig,bpy.data.actions[na],progress);poses.fitting(rig,prop)
  frame(cam,yaw,el)
  poses.fit(cam,[ob,prop],yaw,el,400/380,1.10)
  render('shot'+str(i),600,570)
 external('board')
if mode in ('all','sheet'):final_sheet()
if mode=='bones':
 rig=import_rig()
 export={}
 for a in bpy.data.actions:
  for fraction in ([0] if not a.frame_range[1] else [0,.25,.5,.625,.75,1.]):
   action(rig,a,fraction)
   transforms={}
   for bone in rig.pose.bones:
    M=np.array(bone.matrix@bone.bone.matrix_local.inverted())
    M[:3,3]*=1000;transforms[bone.name]=M
   inv=np.linalg.inv(transforms['chest2'])
   export[a.name+str(fraction)]={k:inv@v for k,v in transforms.items()}
 pickle.dump(export,open('tmp/mats','wb'))
if mode in ('all','audit'):
 test_clearance()
 poses.checks(import_rig,camera,action,frame,render)
 external('contacts');external('verify')
def gameplay():
 # At 1080p, a 65 degree vertical FOV has a focal length of about 848 pixels.
 # Render a center crop, preserving that pixel scale.
 for suffix in ['','-far']:
  rig=import_rig('out/cv-rob-3'+suffix+'.glb')
  rest(rig);ob=next(x for x in bpy.context.scene.objects if x.type=='MESH')
  cam=camera();cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL'
  sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.film_transparent=True
  sc.view_settings.view_transform='Standard';s=sc.display.shading;s.light='FLAT';s.show_object_outline=False;s.color_type='TEXTURE'
  for m in ob.data.materials:
   n=m.node_tree.nodes;n.active=next(x for x in n if x.type=='TEX_IMAGE' and 'color' in x.image.name)
  for d,size in [(2,1000),(15,146),(40,70)]:
   cam.data.angle_y=2*math.atan(size/(2*848))
   cam.location=(.37*d,-.93*d,1.54)
   cam.rotation_euler=(Vector([0,0,.935])-cam.location).to_track_quat('-Z','Y').to_euler()
   render('play'+suffix+str(d),int(size*.6),size)
if mode in ('seams','bind'):
 rig=import_rig();G=design();layout(G)
 baked=pickle.load(open('tmp/bake.bin','rb'))
 for g,h in zip(G,baked):
  assert np.max(abs(g['p']-h['p']))<.001
  assert g['rect']==h['rect']
  g['uv']=h['uv']
 finish_mesh(make(G,rig));external('package');external('verify')
if mode=='bind':
 rig=import_rig('out/cv-rob-3.glb');rest(rig);cam=camera();studio()
 ob=next(x for x in bpy.context.scene.objects if x.type=='MESH')
 render_motion(rig,cam,ob)
 poses.checks(import_rig,camera,action,frame,render)
 external('contacts')
if mode in ('all','play','seams','bind'):gameplay()
