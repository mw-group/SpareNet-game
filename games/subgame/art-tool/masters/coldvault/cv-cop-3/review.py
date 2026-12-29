import bpy,numpy as np,math
from mathutils import Matrix,Vector
from studio import setup,shot,pose,flat
from pathlib import Path
def rifle():
 # grip, fore-end, stock with comb, barrel, sight tube and rings. Only a fitting prop
 import bmesh
 bm=bmesh.new()
 def block(x,y,z,w,h,d,i=0,ang=0):
  verts=bmesh.ops.create_cube(bm,size=1)['verts']
  for v in verts:
   v.co=Vector((v.co.x*w,v.co.y*h,v.co.z*d))
   v.co=Matrix.Rotation(ang,3,'X')@v.co+Vector((x,y,z))
   for f in v.link_faces:f.material_index=i
 def lathe(y,levels,i=0,n=16):
  prev=None
  for z,R in levels:
   ring=[bm.verts.new((math.sin(k*math.tau/n)*R,y+math.cos(k*math.tau/n)*R,z)) for k in range(n)]
   if prev:
    for j in range(n):
     f=bm.faces.new([prev[j-1],prev[j],ring[j],ring[j-1]]);f.material_index=i;f.smooth=True
   else:bm.faces.new(ring).material_index=i
   prev=ring
  bm.faces.new(ring[::-1]).material_index=i
 block(0,0,0,32,104,43,1,.22);block(0,65,19,47,69,188)
 block(0,86,203,45,47,194,1)
 block(0,4,87,37,97,59,0,-.14)
 block(0,59,-171,45,53,204,1)
 block(0,24,-230,46,80,89,1,-.12);block(0,25,-276,49,121,18)
 block(0,86,-115,43,15,99)
 for i in range(7):block(0,89,127+22*i,48,26,10)
 lathe(94,[(246,17),(327,17),(333,12),(591,10),(597,16),(648,16),(650,12)])
 for z in [603,620,637]:lathe(94,[(z,16.5),(z+7,16.5)],2)
 block(0,104,8,28,14,164)
 for z in [-43,46]:
  block(0,120,z,32,24,16);lathe(138,[(z-8,23),(z+8,23)])
 lathe(138,[(-141,24),(-84,24),(-67,18),(73,17),(112,29),(167,29)])
 for z in [-130,-101,133,156]:lathe(138,[(z,30 if z>0 else 25),(z+5,30 if z>0 else 25)],2)
 block(0,158,3,22,20,22,2)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 me=bpy.data.meshes.new('Check rifle');bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('Check rifle',me);bpy.context.collection.objects.link(o)
 for c in [(39,42,45),(61,51,44),(78,81,81)]:
  m=bpy.data.materials.new('Fitting');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=tuple((i/255)**2.2 for i in c)+(1.,);me.materials.append(m)
 return o
def place(arm,prop,n,f,theta):
 pose(arm,n,f)
 prop.matrix_world=arm.pose.bones['hold.R'].matrix@Matrix.Scale(.001,4)
 bpy.context.view_layer.update()
def getpoints(ob):
 me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
def fit(p,theta,tilt,aspect):
 a,b=np.radians([theta,tilt]);s=np.sin;c=np.cos
 R=np.array([[c(a),s(a),0],[-s(a)*s(b),c(a)*s(b),c(b)],[s(a)*c(b),-c(a)*c(b),s(b)]])
 q=p@R.T;d=np.ptp(q,axis=0)
 return (.5*(q.max(0)+q.min(0)))@R,max(d[1],d[0]/aspect)
def check(ob,arm):
 sc=setup();prop=rifle()
 flat(ob)
 # freeze the skinned meshes at two frames per clip into orthographic contact sheets
 for which in [0,1]:
  copies=[]
  for i,act in enumerate(sorted(bpy.data.actions,key=lambda a:a.name)):
   n=act.name;f=int(act.frame_range[1]*[.25,.78][which])
   angle=[-39,43][which];tilt=6
   place(arm,prop,n,f,angle)
   cen,height=fit(getpoints(ob),angle,tilt,.81)
   sca=1.68/height
   m=Matrix.Translation(((i%7-3)*1.65,0,(2.5-i//7)*2.0))@Matrix.Scale(sca,4)@Matrix.Rotation(-math.radians(tilt),4,'X')@Matrix.Rotation(-math.radians(angle),4,'Z')@Matrix.Translation(-Vector(cen))
   ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
   frozen=bpy.data.objects.new('sample',bpy.data.meshes.new_from_object(ev));bpy.context.collection.objects.link(frozen);frozen.matrix_world=m
   gun=prop.copy();bpy.context.collection.objects.link(gun);gun.matrix_world=m@prop.matrix_world
   copies.extend([frozen,gun]);print(i,n,f)
  prop.hide_render=True;ob.hide_render=True
  shot(sc,'review'+str(which),1848,1920,12,(0,0,0),samples=1)
  ob.hide_render=False;prop.hide_render=False
  for c in copies:bpy.data.objects.remove(c,do_unlink=True)
 # face & side after fitting
 arm.animation_data.action=None;prop.hide_render=True
 for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
 shot(sc,'revhead',660,660,.42,(0,-.037,1.612),35,samples=3)
def audit(ob,a,cs,geo):
 from collections import defaultdict
 P,W,F,UV,L=geo
 I=np.stack((F.ravel(),np.roll(F,-1,axis=1).ravel()))
 I=I[:,::2];ID=np.repeat(L,3)[::2]
 def lengths(p):return np.linalg.norm(p[I[0]]-p[I[1]],axis=1)
 orig=lengths(P)
 peaks=np.ones(len(orig));stretches=np.zeros(len(orig));names=['']*len(orig);fcount=0
 for act in bpy.data.actions:
  for frame in np.unique(np.linspace(0,act.frame_range[1],9).astype(int)):
   pose(a,act.name,int(frame));q=getpoints(ob);fcount+=1
   l=lengths(q)
   ratio=l/np.maximum(.008,orig)
   diff=l-orig
   for k in np.nonzero(diff>stretches)[0]:names[k]=act.name
   stretches=np.maximum(stretches,diff)
   peaks=np.maximum(peaks,ratio)
 print(fcount,'sampled')
 for name in sorted(set(c.name for c in cs)):
  m=np.array([c.name==name for c in cs])[ID];p=np.where(m,stretches,-1).argmax()
  if stretches[p]>.004:print(name,'max increase mm',round(stretches[p]*1000,1),'ratio',round(peaks[m].max(),2),'worst',names[p],np.round(P[I[:,p]]*1000).astype(int).tolist())
def reloadmodel(lod=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=60
 path=Path('out','cv-cop-3'+('-far' if lod else '')+'.glb').absolute()
 bpy.ops.import_scene.gltf(filepath=str(path),bone_heuristic='BLENDER')
 ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
 arm=ob.parent
 if arm.animation_data:
  arm.animation_data.use_nla=False;arm.animation_data.action=None
 for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update()
 for m in ob.data.materials:
  tree=m.node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
  bs.inputs['Base Color'].links[0].from_node.name='color'
 print('Reimported',path,ob.name,arm.name,ob.dimensions[:],flush=True)
 return ob,arm
def testlod():
 for lod in (True,False):
  ob,arm=reloadmodel(lod);sc=setup()
  t='distance' if lod else 'menu'
  shot(sc,t,480,970,1.87,angle=17,samples=5)
  flat(ob)
  shot(sc,t+'-flat',330,685,1.87,angle=-17,samples=2)
  if not lod:
   shot(sc,'rest-check',780,790,.883,(0,-.03,1.392),angle=-18,samples=2)
def beauty():
 ob,arm=reloadmodel()
 sc=setup()
 # reduce specular blowout on canvas and open light under bill
 sc.view_settings.exposure=-.27
 bpy.ops.object.light_add(type='AREA',location=(.3,-2,1.1))
 key=bpy.context.object;key.data.energy=48;key.data.size=2.8
 key.rotation_euler=(Vector((0,0,1.57))-key.location).to_track_quat('-Z','Y').to_euler()
 for mode in ['key','diffuse']:
  if mode=='diffuse':flat(ob);sc.view_settings.exposure=0
  for i,ang in enumerate([0,90,180,-38]):
   shot(sc,mode+str(i),626,1270,1.86,angle=ang,samples=12 if mode=='key' else 3)
  shot(sc,mode+'4',846,1320,.468,(0,-.032,1.579),angle=23 if mode=='key' else 0,tilt=1,samples=18 if mode=='key' else 4)
def moments():
 ob,arm=reloadmodel();sc=setup();prop=rifle()
 sc.view_settings.exposure=-.27
 moments=[('run-f',11,-56,4),('crouch-f',11,57,7),('rifle-fire',3,48,4),('rifle-reload',72,-36,8),('work',67,54,9),('out-back',41,-50,21),('glad',44,-27,3),('stand-1',88,-26,4)]
 for i,(n,f,angle,tilt) in enumerate(moments):
  place(arm,prop,n,f,angle);p=getpoints(ob)
  prop.hide_render=n not in ('rifle-fire','rifle-reload','stand-1')
  if not prop.hide_render:p=np.vstack((p,np.array([tuple(prop.matrix_world@v.co) for v in prop.data.vertices])))
  center,height=fit(p,angle,tilt,1.)
  shot(sc,'moment'+str(i),700,700,height*1.11,center,angle,tilt,samples=10)
def clearance(ob,a,cs,geo):
 from mathutils.bvhtree import BVHTree
 P,W,F,UV,L=geo
 chartgeom=lambda names:F[np.array([c.name in names for c in cs])[L]]
 vest=chartgeom(['vest','tuck'])
 checks={n:np.unique(chartgeom([n])) for n in ('cinch','shoulder','webbing','stripe','adjuster')}
 lows={n:(100.,None,None) for n in checks};n=0
 for action in [None]+list(bpy.data.actions):
  for frame in ([0] if action==None else range(int(action.frame_range[1])+1)):
   if action:pose(a,action.name,int(frame))
   q=getpoints(ob);n+=1
   bvh=BVHTree.FromPolygons(q.tolist(),vest.tolist(),all_triangles=True)
   for part,ids in checks.items():
    for k in ids:
     near,normal,idx,d=bvh.find_nearest(Vector(q[k]))
     delta=(Vector(q[k])-near).dot(normal)*1000
     if delta<lows[part][0]:lows[part]=(delta,(action.name if action else 'rest',int(frame)),P[k]*1000)
   if action is None:print('rest fit',lows)
 print('fit',n,lows)
 import json
 Path('tmp/fit.json').write_text(json.dumps(dict(samples=n-1,results={k:round(-v[0],2) for k,v in lows.items()})))
