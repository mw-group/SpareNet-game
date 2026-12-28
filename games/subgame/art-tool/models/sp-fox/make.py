"""Rebuild with node blender.mjs make.py. All assets are local."""
import bpy,sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
for path in ['out','tmp']:Path(path).mkdir(exist_ok=True)
from sculpt import *
from rig import *
from mathutils.bvhtree import BVHTree
from collections import Counter
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(root/'refs/sp-moves.glb'))
rig=next(o for o in sc.objects if o.type=='ARMATURE')
for o in list(sc.objects):
 if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
print('Imported',len(rig.data.bones),len(bpy.data.actions),flush=True)
def weights():
 j=np.zeros((len(V),4),int);ws=j.astype(float)
 for i,w in enumerate(W):
  for l,(k,v) in enumerate(w.items()):j[i,l]=names.index(k);ws[i,l]=v
 return j,ws
J,Q=weights()
def pose(action):
 m=skin(action)
 points=np.hstack((V,np.full((len(V),1),1000.)))
 return np.einsum('fvjab,vj,vb->fva',m[:,J,:3,:],Q,points,optimize=True)
def collisions(p):
 b=BVHTree.FromPolygons(p.tolist(),F.tolist(),all_triangles=True)
 one=[]
 for i,j in b.overlap(b):
  if i<j and not set(F[i]).intersection(F[j]):one.append((i,j))
 return one
def occlusion():
 from mathutils import Vector
 from raster import normals
 b=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
 no=normals(V,F)
 rng=np.random.default_rng(7)
 samples=128
 vec=rng.standard_normal((samples,3))
 vec=vec/np.linalg.norm(vec,axis=1,keepdims=True)
 result=[]
 for p,n in zip(V,no):
  occ=0;org=Vector(p+n*1.9)
  for d in vec:
   h=d+n;h/=max(.001,np.linalg.norm(h))
   _,_,i,dep=b.ray_cast(org,Vector(h),300)
   if i is not None:occ+=max(0,1-dep/300)**1.48
  result.append(occ/samples)
 return np.array(result)

from build import create
from package import notes
from measure import audit
from refine import refine
from layout import sheet

# Fit the same rest cage against every clip. No action is edited.
from refine import polish,finish,settle,sleeve
control=V.copy()
if 'cached' in args:
 state=np.load('tmp/settled.npz')
 assert np.array_equal(state['F'],F)
 V[:]=state['V']
 for i,(ids,ws) in enumerate(zip(state['J'],state['Q'])):
  W[i]={names[k]:float(x) for k,x in zip(ids,ws) if x>0}
else:
 refine()
 polish()
 finish(control)
 sleeve()
 settle()
J,Q=weights()
print('Checking the rest cage',flush=True)
pairs=collisions(V)
assert not pairs
assert abs(V[:,2].min())<.03
print('Baking color',flush=True)
ao=occlusion()
np.save('tmp/ao.npy',ao)
ob,uv,atlas,results=create(rig,ao,1 if 'fast' in args else 2)
sheet(ob,uv,atlas,pose)
if 'fast' not in args:
 print('Reviewing all 876 samples',flush=True)
 contacts=audit(pose,1,'tmp/after.txt')
 notes('out/sp-fox.glb',contacts)
print('Done',flush=True)
