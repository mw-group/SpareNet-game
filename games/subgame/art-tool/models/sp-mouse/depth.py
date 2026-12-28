import collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from rig import *
from model import *
from audit import hits
def label(k):
 if k.startswith(('thumb','tip','arm')):return 'arm'+k[-1]
 if k.startswith(('leg','sole')):return 'leg'+k[-1]
 if k.startswith(('ear','back','root','rim')):return 'ear'+k[-1]
 if k in ('face','nape','cave'):return 'head'
 return k
tag=np.array(list(map(label,lab)),dtype="U12")
regions={k:F[tag==k].tolist()for k in set(tag)}
regionverts={k:set(np.ravel(v)) for k,v in regions.items()}
def sample(P,ps):
 arr=collections.defaultdict(set)
 for i,k in ps:
  a,b=tag[i],tag[k]
  if a==b:continue
  arr[a,b].update(F[i]);arr[b,a].update(F[k])
 d={};pts=P.tolist()
 tree=BVHTree.FromPolygons(pts,triangles,all_triangles=True)
 # Check winding of the full mesh just outside each candidate. A point
 # behind a face on an open patch may just be on the other side of a fold.
 def inside(i,a):
  f=next((k for k in faces[i] if tag[k]==a),None)
  if f is None:return False
  p=Vector(pts[i])
  x,y,z=[Vector(pts[r])for r in triangles[f]]
  q=p*.994+(x+y+z)*.002+(y-x).cross(z-x).normalized()*.000002
  ray=Vector((.502143,.67701,.432611)).normalized()
  n=0
  for h in range(64):
   q,normal,ix,dist=tree.ray_cast(q,ray)
   if q is None:break
   n+=1 if normal.dot(ray)>0 else -1
   q+=ray*.000001
  return n>0
 for a,b in arr:
  if b not in d:d[b]=BVHTree.FromPolygons(pts,regions[b],all_triangles=True)
  t=d[b];test=arr[a,b]
  for h in range(4):
   nxt=set()
   for i in test:
    p=Vector(pts[i]);q,n,k,dist=t.find_nearest(p)
    if (q-p).dot(n)>dist*.83 and inside(i,a):
     yield (dist,a,b,i,k)
     if h<3:nxt.update((adj[i]&regionverts[a])-arr[a,b])
   test=nxt;arr[a,b].update(nxt)
triangles=F.tolist()
faces=collections.defaultdict(list)
for k,row in enumerate(triangles):
 for i in row:faces[i].append(k)
adj=collections.defaultdict(set)
for f in F:
 for i in f:adj[i].update(f)
def subsets():
 # Intra-limb surfaces: check fingertips against sleeves, ankles
 # against knees and sections of the sweater against each other.
 for i,l in enumerate(lab):
  t=UV[i,:,1].mean()
  if l=='body':tag[i]='hem' if t<.26 else ('belly' if t<.61 else 'chest')
  if l.startswith('arm'):tag[i]=('sleeve' if t<.36 else 'cuff' if t<.64 else 'hand')+l[-1]
  if l.startswith(('thumb','tip')):tag[i]=l
  if l.startswith('leg'):tag[i]=('ankle' if t<.43 else 'foot')+l[-1]
 regions.clear();regions.update({k:F[tag==k].tolist() for k in set(tag)})
 regionverts.clear();regionverts.update({k:set(np.ravel(v))for k,v in regions.items()})
def run_depth():
 findings={}
 for ac,mm in anims.items():
  peak={}
  for fi,m in enumerate(mm):
   P=posed(m)
   ps=hits(P)
   if detail:ps=[(i,k)for i,k in ps if original[i]==original[k]]
   for dist,a,b,i,k in sample(P,ps):
    key='/'.join(sorted([a,b]));val=(round(dist*1000,1),fi,a,int(i),k)
    if key not in peak or peak[key]<val:peak[key]=val
  print(ac,' '.join('%s %s@%s'%(k,v[0],v[1]) for k,v in sorted(peak.items(),key=lambda t:-t[1][0]) if v[0]>6),flush=True)
  findings[ac]=peak
 json.dump(findings,open('tmp/depth.json' if not detail else 'tmp/local.json','w'))
original=tag.copy()
detail=False
run_depth()
subsets()
detail=True
run_depth()
