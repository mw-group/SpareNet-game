# Relax attachments away from contact in joint space. The armature stays fixed.
from mathutils.bvhtree import BVHTree
def relax_gear():
 mesh=ob.data
 tr=np.array([tuple(t.vertices) for t in mesh.loop_triangles])
 cid=np.array([mesh.attributes['tailor'].data[t.polygon_index].value for t in mesh.loop_triangles])
 core=np.isin(A([k[0] for k in C])[cid],['vest','yoke','arm','palm','digit','thumb','face','seat','trouser','belt','sole','boot','wrap']) | (cid==next(i for i,k in enumerate(C) if k[0]=='hair'))
 edges=np.array([e.vertices[:] for e in mesh.edges])
 skin=tr[core].tolist()
 branch={k:np.unique(tr[np.isin(cid,[i for i,c in enumerate(C) if c[0]==k])]) for k in ['sash','keeper','pouch','cuff','mask','pocket','knot','band','flap']}
 check=np.concatenate(list(branch.values()))
 adj=[[] for v in mesh.vertices]
 for a,b in edges:
  adj[a].append(b);adj[b].append(a)
 base=A(V).copy()
 for step in range(10):
  offset=np.zeros_like(base);hits=0
  for name,t in [('out-back',.47),('out-crouch',.82),('out-side',.47),('hit-back',.82),('land',.82),('ladder',.17),('ladder',.82),('crouch-f',.17),('crouch-r',.47),('jump',.47),('idle',.82),('run-f',.47),('run-l',.47),('run-r',.47),('out-crouch',.47)]:
   pose(name,t)
   model=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   xyz=np.empty(3*len(V),np.float32);model.vertices.foreach_get('co',xyz)
   xyz=xyz.reshape(-1,3)*1000
   tree=BVHTree.FromPolygons(xyz.tolist(),skin,all_triangles=True)
   mats={bone.name:A((bone.matrix@bone.bone.matrix_local.inverted()).to_3x3()) for bone in rig.pose.bones}
   for j in check:
    p=Vector(xyz[j])
    v,n,_,d=tree.find_nearest(p)
    if d<17.9 or n.dot(v-p)<=0:continue
    def backside(q):
     _,normal,_,_=tree.ray_cast(p,q)
     return normal!=None and normal.dot(q)>0
    if sum(backside(Vector(q)) for q in ((.1,.2,1),(-1,.23,.7),(.1,-1,-.34)))<2:continue
    m=sum(w*mats[name] for name,w in W[j].items())
    stepdir=norm(m.T@np.array(v-p))
    delta=stepdir*min(9,d-15)
    if np.linalg.norm(delta)>np.linalg.norm(offset[j]):offset[j]=delta
    hits+=1
  stamp('cloth',step,hits)
  if not hits:break
  # spread a rounded displacement into the next two edgeloops
  idx=np.where(np.linalg.norm(offset,axis=1)>0)[0]
  for _ in range(2):
   nxt=offset.copy()
   for j in idx:
    for k in adj[j]:
     if np.linalg.norm(offset[j])*.68>np.linalg.norm(nxt[k]):nxt[k]=offset[j]*.68
   offset=nxt
   idx=np.where(np.linalg.norm(offset,axis=1)>0)[0]
  for j in idx:
   p=A(V[j])+offset[j]*.8+.20*np.mean(offset[adj[j]],axis=0)
   d=np.linalg.norm(p-base[j])
   if d>30:p=base[j]+30*norm(p-base[j])
   V[j]=p
   mesh.vertices[j].co=p*.001
  mesh.update()
 rig.data.pose_position='REST';bpy.context.view_layer.update()
if 'final' in args or 'load' in args:relax_gear()
