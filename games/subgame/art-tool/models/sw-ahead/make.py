"""Run with node blender.mjs make.py. Use -- proof to also reimport and render."""
import os,sys
sys.path.insert(0,os.getcwd())
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter
from sculpture import *
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for folder in ("tmp","out"):os.makedirs(folder,exist_ok=True)
def check(m,P,verbose=False):
 T=BVHTree.FromPolygons(P,m.F.tolist(),all_triangles=True)
 hits=[(i,j) for i,j in T.overlap(T) if i<j and not set(m.F[i])&set(m.F[j])]
 print('intersections',len(hits),Counter(tuple(sorted([m.part[i],m.part[j]])) for i,j in hits))
 if verbose:
  groups={}
  for i,j in hits:
   key=m.part[i],m.part[j]
   if key not in groups:groups[key]=[]
   for k in [i,j]:
    groups[key].append(tuple(P[m.F[k]].mean(0).round().astype(int).tolist()))
  for k,x in groups.items():print(k,x[:10])
 return hits
def sculpt(m,name):
 me=bpy.data.meshes.new(name)
 me.from_pydata(m.P*[-.001,-.001,.001],[],m.F.tolist());me.update()
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
 shells=[];seen=set()
 for a in bm.verts:
  if a in seen:continue
  s=[a];seen.add(a)
  for b in s:
   for e in b.link_edges:
    c=e.other_vert(b)
    if c not in seen:s.append(c);seen.add(c)
  shells.append(s)
  # open drapes oriented with front out
  if a.link_faces:
   typ=m.part[a.link_faces[0].index]
   if typ in ['mantle','skirt','plate']:
    fs=list({f for k in s for f in k.link_faces})
    if sum((f.normal.x if typ=='plate' else f.normal.y*f.calc_center_median().y)*f.calc_area() for f in fs)<0:bmesh.ops.reverse_faces(bm,faces=fs)
 bm.normal_update()
 print(name,len(m.F),'tris',len(m.P),'verts','shells',list(map(len,shells)),'fork edges',sum(len(e.link_faces)>2 for e in bm.edges),'tiny',sum(f.calc_area()<1e-7 for f in bm.faces))
 hits=check(m,m.P,True)
 tree=BVHTree.FromBMesh(bm);near=[]
 for a in bm.verts:
  for co,n,i,d in tree.find_nearest_range(a.co,.006):
   f=bm.faces[i]
   if a in f.verts or n.dot(a.normal)<.65 or any(e.other_vert(a) in f.verts for e in a.link_edges):continue
   near.append((a.index,i,round(d*1000,1),m.part[i],m.P[a.index].astype(int).tolist()))
 print('close',len(near),near[:14])
 assert len(shells)==(5 if name=='body' else 1)
 assert not hits and not near
 assert all(len(e.link_faces)<=2 for e in bm.edges)
 bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for n in names:ob.vertex_groups.new(name=n)
 for i,w in enumerate(m.W):
  for k,a in w.items():ob.vertex_groups[k].add([i],a/sum(w.values()),'REPLACE')
 m.N=np.array([t.normal[:] for t in me.vertices])*[-1,-1,1]
 for i,f in enumerate(me.polygons):
  f.use_smooth=True
  if not np.array_equal(f.vertices[:],m.F[i]):
   m.tex[i]=m.tex[i][[list(m.F[i]).index(x) for x in f.vertices]]
   m.F[i]=f.vertices[:]
 return ob
a,b=body(),sword()
objs=[sculpt(a,'body'),sculpt(b,'sword')]
if 'check' not in args:
 from wash import bake
 bake(objs,[a,b])
 from writeglb import publish
 from acting import actions
 clips=actions()
 publish([a,b],clips)
 from tests import validate
 validate()
 if 'skip' not in args:
  from inspect_mesh import inspect
  inspect(a,b,clips)
  inspect(a,b,{n:[sample(moves,n,t) for t in np.linspace(0,moves[n][0],max(25,round(30*moves[n][0])+1))] for n in ['roll','run','light3','heavy','rest']})
 if 'proof' in args:
  from finish import blender_check
  blender_check()
 from delivery import notes,sheet
 notes(a,b)
 if not 'skip' in args:sheet()
