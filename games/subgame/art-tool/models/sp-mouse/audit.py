from model import *
from rig import anims
from mathutils.bvhtree import BVHTree
import collections
def hits(P):
 tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
 ps=np.array(tree.overlap(tree))
 if not len(ps):return []
 ps=ps[ps[:,0]<ps[:,1]]
 # contacts at seams are shared edges, not intersections
 a,b=F[ps].transpose(1,0,2)
 return ps[~(a[:,:,None]==b[:,None,:]).any(axis=(1,2))]
def run():
 grouped={}
 for ac,mm in [('rest',[None])]+list(anims.items()):
  counts=collections.Counter();pts=[]
  for f,m in enumerate(mm):
   P=V if m is None else posed(m)
   ps=hits(P)
   for a,b in ps:
    key=tuple(sorted((lab[a],lab[b])))
    counts[key]+=1;pts.append((f,int(a),int(b)))
  grouped[ac]=pts
  print(ac,'intersections per frame:',round(sum(counts.values())/len(mm),1),' '.join('%s/%s %s'%(a,b,round(v/len(mm),1)) for (a,b),v in counts.most_common(13)))
 import json
 json.dump(grouped,open('tmp/hits.json','w'))
if "audit" in __import__("sys").argv:run()
