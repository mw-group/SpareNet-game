"""Minimize local stretch on the shoulder and crotch using the actual action poses.
The optimizer redistributes existing influences only, with a small trust region.
"""
import numpy as np
import bpy
import model as M
def relax(obj,rig,action):
 names=[b.name for b in rig.data.bones]
 slots={name:i for i,name in enumerate(names)}
 V=np.asarray([list(v.co)+[1.] for v in obj.data.vertices])
 W=np.zeros((len(V),len(names)))
 for i,d in enumerate(M.weights):
  for b,w in d.items():W[i,slots[b]]=w
 access=np.where((W>.001)&(W<.999),1.,0.)
 for i in range(len(V)):
  if (V[i,1]>.14 and .45<V[i,2]<.63) or not any(access[i,k] and (names[k].startswith('leg') or names[k].startswith('arm')) for k in range(len(names))):access[i]=0
 tris=np.array([list(t.vertices) for t in obj.data.loop_triangles])
 tris=tris[access[tris].any((1,2))]
 # Adjacent charts retain the same influence where they split on export
 chosen,tris=np.unique(tris,return_inverse=True)
 tris=tris.reshape(-1,3)
 W=W[chosen];V=V[chosen];access=access[chosen]
 matrices=[]
 for clip in bpy.data.actions:
  arc=clip.frame_range
  for i in sorted(set(np.linspace(*arc,num=min(11,int(arc[1]-arc[0])+1)).round().astype(int))):
   action(clip.name,int(i))
   matrices.append([np.asarray(rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted())[:3] for n in names])
 rig.data.pose_position='REST';bpy.context.view_layer.update()
 A=np.array(matrices)
 i0,i1,i2=tris.T
 def geom(p):
  u=p[:,i1]-p[:,i0];v=p[:,i2]-p[:,i0]
  a=np.cross(u,v)
  s=np.maximum(np.linalg.norm(a,axis=-1),1.e-9)
  return u,v,s,a/s[...,None]
 _,_,rest,n0=geom(V[None,:,:3])
 # Interpolate rotations to get a coarse reference normal, independent of the changing geometry
 norm=np.einsum('pbik,tb,tk->pti',A[:,:,:,:3],np.mean(W[tris],axis=1),n0[0],optimize=True)
 norm/=np.maximum(np.linalg.norm(norm,axis=2,keepdims=True),.001)
 ids,bones=np.where(W>0)
 response=(A[:,bones]@V[None,ids,:,None])[:,:,:,0]
 active=np.sum(access,axis=-1)
 def project(Y):
  return (Y-(Y*access).sum(1)[:,None]/np.maximum(active[:,None],1))*access
 # Demean to decouple the weights from root motion
 avg=np.zeros((len(chosen),len(A),3))
 np.add.at(avg,ids,response.transpose(1,0,2))
 response-=avg[ids].transpose(1,0,2)/np.bincount(ids)[ids][None,:,None]
 base=np.einsum('pbik,vb,vk->pvi',A,W,V,optimize=True)
 init=W.copy();step=np.zeros_like(W);square=np.zeros_like(W)
 def colsum(D,ix):
  return np.stack([np.bincount(ix,v,minlength=len(V)) for v in D.T],axis=1)
 for it in range(130):
  x=np.zeros((len(V),len(A),3))
  np.add.at(x,ids,response.transpose(1,0,2)*(W-init)[ids,bones,None,None])
  u,v,length,actual=geom(base+x.transpose(1,0,2))
  ratio=length/rest
  oriented=(actual*norm).sum(-1)*ratio
  if it in (0,129):print('Motion area ratios',np.quantile(ratio,[0,.001,.999,1]),'under 0.17',np.sum(ratio<.17),'reversed',np.sum(oriented<0))
  slope=24*np.minimum(ratio-.251,0)+np.minimum(ratio-.36,0)+.17*np.maximum(ratio-2.3,0)
  align=np.minimum(oriented-.27,0)*.16
  weight=(actual*slope[:,:,None]+norm*align[:,:,None])/rest[:,:,None]
  du=np.cross(v,weight);dv=np.cross(weight,u)

  dV=np.zeros_like(base.transpose(1,0,2))
  np.add.at(dV,i1,du.transpose(1,0,2));np.add.at(dV,i2,dv.transpose(1,0,2));np.add.at(dV,i0,(-du-dv).transpose(1,0,2))
  grad=np.zeros_like(W)
  grad[ids,bones]=np.einsum('vpk,pvk->v',dV[ids],response)
  grad=project(grad+3*(W-init))
  step=.89*step+.11*grad;square=.96*square+.04*grad*grad
  W-=.0045*(1-it/136)*project(step/(np.sqrt(square)+.00001))
  for _ in range(7):
   W=np.minimum(np.maximum(W,np.maximum(0,init-.109)),init+.109)
   W=init+project(W-init)
 for local,vertex in enumerate(chosen):
  if not active[local]:continue
  w=np.maximum(W[local],0);w/=w.sum()
  for k in np.where(access[local])[0]:
   obj.vertex_groups[names[k]].add([int(vertex)],float(w[k]),'REPLACE')
