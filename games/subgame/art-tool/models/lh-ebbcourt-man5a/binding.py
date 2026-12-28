"""Optimize blends at the shoulders and hips against the actual range of motion."""
import numpy as np
def get_frames(sc,rig):
 frames=[]
 rig.animation_data.use_nla=False
 rig.data.pose_position='POSE'
 for act in __import__('bpy').data.actions:
  for bone in rig.pose.bones:bone.matrix_basis=__import__("mathutils").Matrix.Identity(4)
  rig.animation_data.action=act
  rig.animation_data.action_slot=act.slots[0]
  for frame in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
   sc.frame_set(frame)
   frames.append([np.array(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones])
 rig.data.pose_position='REST'
 sc.frame_set(0)
 return np.array(frames),[b.name for b in rig.pose.bones]
def optimize(g,f,ids,frames,names):
 p=np.array(g.P)
 w=np.array([[w.get(b,0) for b in names] for w in g.W])
 m=frames.copy();m[:,:,:3,3]*=1000
 def dot(x,y):
  return np.sum(x*y,axis=-1)
 def length(a):
  return np.sqrt(dot(a,a)+1e-13)
 for bone,parent,reg,ht,dist in [('leg','hips',['short','trunks'],750,102),('arm','chest',['arm','jersey'],1215,112)]:
  for s in ['R','L']:
   a,b=names.index(parent),names.index(bone+s)
   select=(abs(p[:,2]-ht)<dist)&(p[:,0]*(1 if s=='R' else -1)>(20 if bone=='leg' else 90))&(w[:,a]+w[:,b]>.989)
   tri=f[np.isin(ids,reg)&select[f].any(1)]
   vr,local=np.unique(tri,return_inverse=True)
   tri=local.reshape(-1,3)
   i,j,k=tri.T
   rest=p[vr]
   w0=w[vr,b].copy()
   blend=w0.copy()
   valid=select[vr]
   total=w[vr,a]+w0
   # Representative motions by angular separation.
   rot=m[:,a,:3,:3].transpose(0,2,1)@m[:,b,:3,:3]
   separation=np.sum((rot-np.eye(3))**2,axis=(1,2))
   use=[]
   for step in range(24):
    t=separation.argmax()
    if separation[t]<.043:break
    use.append(t)
    separation=np.minimum(separation,np.sum((rot-rot[t])**2,axis=(1,2)))
   r=rot[use]
   base=m[use,a,:3,:3].transpose(0,2,1)
   off=(base@(m[use,b,:3,3]-m[use,a,:3,3])[...,None]).transpose(0,2,1)
   d=rest@r.transpose(0,2,1)+off-rest
   edge=np.stack([rest[j]-rest[i],rest[k]-rest[i]],axis=1)
   # dual tangent coordinates, independent of triangle aspect ratio
   mat=np.linalg.inv(np.linalg.cholesky(edge@edge.transpose(0,2,1)))
   X,Y=(mat@edge).transpose(1,0,2)
   N=np.cross(X,Y)
   phi=np.arccos(np.clip((np.trace(r,axis1=1,axis2=2)-1)*.5,-1,1))
   axis=np.stack([r[:,2,1]-r[:,1,2],r[:,0,2]-r[:,2,0],r[:,1,0]-r[:,0,1]],1)
   axis=axis/length(axis)[:,None]
   axis=axis[:,None,:]
   theta=phi[:,None,None]*w0[tri].mean(axis=1)[None,:,None]
   goal=N*np.cos(theta)+np.cross(axis,N)*np.sin(theta)+axis*dot(axis,N)[...,None]*(1-np.cos(theta))
   target=w0.copy()
   strength=.35
   def cost_grad(bld):
    vb=rest+d*bld[None,:,None]
    U,V=(mat@np.stack([vb[:,j]-vb[:,i],vb[:,k]-vb[:,i]],axis=2)).transpose(2,0,1,3)
    cr=np.cross(U,V)
    area=length(cr)
    signed=dot(cr,goal)
    # Restrict local area loss and folded faces.
    grad=cr*(.11*(area-1)+4*np.minimum(area-.45,0))[...,None]/area[...,None]
    grad+=goal*(.42*np.minimum(signed-.31,0))[...,None]
    gradU=np.cross(V,grad)+U*(.11*(dot(U,U)-1))[...,None]+V*(.09*dot(U,V))[...,None]
    gradV=np.cross(grad,U)+V*(.11*(dot(V,V)-1))[...,None]+U*(.09*dot(U,V))[...,None]
    u,v=(mat.transpose(0,2,1)@np.stack([gradU,gradV],axis=2)).transpose(2,0,1,3)
    gradw=np.zeros(len(vr))
    for q,t in zip((i,j,k),(-u-v,u,v)):
     gradw+=np.bincount(q,weights=dot(d[:,q],t).mean(axis=0),minlength=len(vr))
    return gradw+strength*(bld-target)
   mu=var=0
   for l in range(95):
    grad=cost_grad(blend)
    mu=mu*.87+grad*.13;var=var*.981+grad**2*.019
    blend=np.where(valid,np.clip(blend-(.018*(1-l/97))*mu/(np.sqrt(var)+1.e-7),0,total),w0)
   w[vr,b]=blend
   w[vr,a]=total-blend
 for i,row in enumerate(w):
  row[row<.001]=0;row/=row.sum()
  g.W[i]={b:t for b,t in zip(names,row) if t>0}
