import numpy as np
from mathutils.bvhtree import BVHTree
def check(shapes):
 ts=[]
 for p in shapes:
  pos=p.pos[p.tri]
  uv=p.uv*4096
  area=np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)/2
  a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];A=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
  ts.append(BVHTree.FromPolygons(p.verts,p.tri,all_triangles=True))
  s=ts[-1].overlap(ts[-1])
  issues=[(i,j) for i,j in s if i<j and len(set(p.tri[i])&set(p.tri[j]))==0]
  print('CHECK',p.name,'degenerate',np.sum(area<1.e-5),np.sum(A<1.e-4),'self',len(issues),'density',round(10*np.sqrt(A.sum()/area.sum()),2),uv.min(),uv.max())
  assert not issues and np.min(area)>1.e-5 and np.min(A)>1.e-4
  for k,t in enumerate(ts[:-1]):
   i=ts[-1].overlap(t)
   assert not i,(p.name,shapes[k].name,len(i))
def glove_contact(model,acts):
 from rig import world,bind,posed_arms,arms,names,acc,align,inv,vec
 hands=list(posed_arms())
 for k,f in [('idle',0),('reload',14),('reload-empty',64),('fire',2)]:
  m=world(acts[k][f]);gun=m[38]@inv(align)
  verts=[];tri=[]
  for p in model:
   j=names.index(p.joint)
   tri.extend(p.tri+len(verts))
   verts.extend(vec(inv(gun)@m[j]@inv(bind[j])@(bind[38]@inv(align)),p.pos*.001)*1000)
  tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
  print('CONTACT',k,f)
  for j,(pose,_,_) in enumerate(hands):
   if j==1 and k.startswith('reload') or j==0 and k=='fire':continue
   x=vec(inv(gun),pose(m)*.001)*1000
   a=arms[0]['meshes'][j]['primitives'][0]['attributes']
   J=acc(arms,a['JOINTS_0'])[:,0]
   def distance(point):
    v,n,_,d=tree.find_nearest(point)
    return np.sign(n.dot(Vector(point)-v))*d
   from mathutils import Vector
   for bone in range(4+18*j,20+18*j):
    px=x[J==bone]
    d=np.array([distance(pt) for pt in px])
    print(names[bone],round(min(d),2),round(np.percentile(d,15),2),px[np.argmin(d)].round(1))
def travel(model,acts):
 from rig import world,bind,names,inv,vec,gunbind,align
 static=[(p.name,BVHTree.FromPolygons(p.verts,p.tri,all_triangles=True)) for p in model if p.joint=='gun']
 for key in ['fire','reload-empty']:
  hits={}
  for j,f in enumerate(acts[key]):
   m=world(f)
   for p in model:
    if p.joint in ('gun','part2'):continue
    k=names.index(p.joint)
    x=vec(align@inv(m[38])@m[k]@inv(bind[k])@gunbind,p.pos*.001)*1000
    tree=BVHTree.FromPolygons(x,p.tri,all_triangles=True)
    for s,t in static:
     if t.overlap(tree):hits.setdefault(s+' '+p.name,[]).append(j)
  print('travel',key,hits)
  assert not hits
def folds(model):
 for p in model:
  tr=p.uv
  m=np.linalg.det(tr[:,1:]-tr[:,0:1]);edges={};errors=0
  for i,t in enumerate(tr):
   for a,b in zip(t,t[[1,2,0]]):
    if (*b,*a) in edges:
     j=edges[(*b,*a)]
     if m[j]*m[i]<0:errors+=1
    edges[(*a,*b)]=i
  assert not errors,(p.name,errors)

def reimport(high,low):
 import bpy,os
 for label in ['w','vm']:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.context.scene.render.fps=30
  bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=os.path.abspath('out/'+label+'-smg-police.glb'))
  scene=bpy.context.scene
  print('meshes imported',[(o.name, len(o.data.loop_triangles),o.name in scene.objects) for o in bpy.data.objects if o.type=='MESH'])
  ms=[o for o in scene.objects if o.type=='MESH']
  bones=[len(o.data.bones) for o in scene.objects if o.type=='ARMATURE']
  count=sum(len(o.data.loop_triangles) for o in ms)
  print('REIMPORT',label,len(ms),count,bones,[(clip.name,clip.frame_range[:]) for clip in bpy.data.actions])
  assert count==(low if label=='w' else high)
  if label=='vm':
   assert bones==[49] and len(bpy.data.actions)==11
  else:assert len(ms)==1 and not bones
