"""Find small local adjustments to keep triangles open at extreme joint angles.
A fitting pass used while authoring. Final joint weights live in sculpt.py."""
import bpy
import numpy as np
import sculpt as s
def solve(body,arm,pose):
 me=body.data
 me.calc_loop_triangles()
 tris=np.array([tuple(t.vertices) for t in me.loop_triangles],int)
 bones=list(arm.data.bones)
 names=[b.name for b in bones]
 co=np.array([tuple(v.co) for v in me.vertices])
 bindings=[b.matrix_local.inverted() for b in bones]
 mat=[]
 for a in bpy.data.actions:
  for f in range(1,int(a.frame_range[1])+1):
   pose(a.name,f)
   mat.append([np.asarray(arm.pose.bones[b.name].matrix@inv)[:3] for b,inv in zip(bones,bindings)])
 mat=np.array(mat,dtype=np.float32)
 weights=np.zeros((len(co),len(bones)),np.float32)
 for i,w in enumerate(s.W):
  for n,value in w.items():weights[i,names.index(n)]=value
 verts=np.einsum('fnij,vj,vn->fvi',mat,np.column_stack([co,np.ones(len(co))]).astype(np.float32),weights,optimize=True)
 orig=weights.copy()
 def area(p):
  return np.linalg.norm(np.cross(p[...,1,:]-p[...,0,:],p[...,2,:]-p[...,0,:]),axis=-1)
 rest=area(co[tris])
 score=area(verts[:,tris,:])/rest
 look={tuple(np.round(pos,4)):i for i,pos in enumerate(co)}
 def mirror(i):
  return look.get(tuple(np.round(co[i]*[-1,1,1],4)),i)
 def candidates(i):
  change=[]
  if co[i,2]>1.15 or abs(co[i,0])<.001:return []
  for j in set([i,mirror(i)]):
   which=weights[j].nonzero()[0]
   if len(which)<2:return []
   a,b=which[0],which[-1]
   if names[a].startswith('shin'):return []
   delta=np.einsum('fij,j->fi',mat[:,a]-mat[:,b], np.append(co[j],1))
   local,point=np.where(tris==j)
   change.append((j,a,b,delta,local,point))
  return change
 for it in range(7):
  val=np.minimum(score.min(axis=0),.52/score.max(axis=0))
  print('area fitting',it,score.min(),score.max(),np.count_nonzero(val<.14))
  tried=set()
  for t in np.argsort(val):
   if val[t]>.145:break
   for v in tris[t]:
    if v in tried:continue
    tried|={v,mirror(v)}
    change=candidates(v)
    if not change:continue
    j,a,b,*_=change[0]
    drift=weights[j,a]-orig[j,a]
    moves=np.arange(-.145,.15,.005)-drift
    moves=moves[(moves+weights[j,a]>=.001)&(moves<=weights[j,b]-.001)]
    moves=np.append(0,moves)
    loss=.02*((moves+drift)/.15)**2
    for j,a,b,delta,local,point in change:
     p=verts[:,tris[local]]
     q=p.copy()
     q[:,np.arange(len(local)),point,:]+=delta[:,None]
     def norm(x):return np.cross(x[:,:,1]-x[:,:,0],x[:,:,2]-x[:,:,0])/rest[None,local,None]
     x=norm(p);y=norm(q)-x
     aa=(x*x).sum(axis=-1)
     bb=2*(x*y).sum(axis=-1)
     cc=(y*y).sum(axis=-1)
     ratios=np.sqrt(np.abs(aa[...,None]+moves*(bb[...,None]+moves*cc[...,None])))
     low=np.minimum(ratios.min(axis=(0,1)),.52/ratios.max(axis=(0,1)))
     loss+=np.maximum(0,.15-low)**2*80+(np.maximum(0,.15-np.minimum(ratios.min(axis=0),.52/ratios.max(axis=0)))**2).sum(axis=0)*15
    step=moves[loss.argmin()]
    if abs(step)<.001:continue
    for j,a,b,delta,local,point in change:
     verts[:,j,:]+=delta*step
     weights[j,a]+=step;weights[j,b]-=step
     score[:,local]=area(verts[:,tris[local]])/rest[None,local]
 for j in np.where(np.max(np.abs(weights-orig),axis=1)>.0005)[0]:
  print('fit',j,co[j].round(3),{names[k]:round(float(weights[j,k]),5) for k in np.where(weights[j])[0]})
