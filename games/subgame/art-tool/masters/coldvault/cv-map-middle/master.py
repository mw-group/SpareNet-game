"""Construct the survey shell, high resolution study and game cut."""
import numpy as np, math
from pathlib import Path
import fit,geo
def repair(v,t,u):
 # A vertex contracted at a course joint can inherit the UV of the short edge.
 # Reproject those faces on their two largest axes.
 d=np.linalg.det(u[:,1:]-u[:,:1])
 for i in np.flatnonzero(abs(d)<1.e-7):
  q=v[t[i]]
  n=np.cross(q[1]-q[0],q[2]-q[0])
  k=abs(n).argmax()
  u[i]=q[:,geo.axes[k]]/4
 return u
def highres(parts,room):
 # Subdivide the architectural master before the contact transfer.
 v,t,uv,m=parts
 a,b,c=v[t].transpose(1,0,2)
 ab,bc,ca=(a+b)*.5,(b+c)*.5,(c+a)*.5
 result=[]
 for x,y,z in [(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]:result.append(np.stack((x,y,z),axis=1))
 q=np.concatenate(result,0).reshape(-1,3)
 v,ix=np.unique(q.round(7),axis=0,return_inverse=True)
 # Windblown chips on the sandstone in the study
 x,y,z=v.T
 keep=(x<-30.025)&(y>5.04)
 x[keep]+=.033*np.sin(17*z[keep]+14*y[keep])+.027*np.cos(22*z[keep]-.58*y[keep])
 return v,ix.reshape(-1,3)
def merge(pieces):
 v=[];t=[];m=[];u=[];start=0
 for points,faces,uv,meta in pieces:
  v.append(points);t.append(start+faces);start+=len(points);m.extend(meta);u.append(uv)
 return np.vstack(v),np.vstack(t),np.vstack(u),m
def build(fast):
 geo.build()
 if not fast:
  study=fit.build(True)
  tot=0
  for room,faces in geo.data.items():
   key='tmp/hi-'+room+'.npz'
   a,b=highres(geo.arrays(faces),room)
   vs=[a];ts=[b];start=len(a)
   for v,t,u,m in study[room]:
    vs.append(v);ts.append(t+start);start+=len(v)
   np.savez(key,v=np.vstack(vs).astype('f'),t=np.vstack(ts).astype('i'))
   tot+=sum(map(len,ts))
  print('High reference',tot,flush=True)
  del study
 game=fit.build()
 for room,faces in geo.data.items():
  base=geo.arrays(faces)
  v,t,u,m=merge([base]+game[room])
  u=repair(v,t,u)
  assert np.isfinite(v).all() and np.isfinite(u).all()
  q=v[t];ns=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
  norms=np.linalg.norm(ns,axis=1)
  if min(norms)<1e-9:raise ValueError((room,q[norms.argmin()]))
  keep=seated(v,t,len(base[1]))
  yield room,(v,t[keep],u[keep],[q for q,hit in zip(m,keep) if hit]),len(base[1])
def transfer(room,v,t,m):
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 src=np.load('tmp/hi-'+room+'.npz')
 top=BVHTree.FromPolygons(src['v'].tolist(),src['t'].tolist(),all_triangles=True)
 # Contact transfer from high master to the lower cage. Cosine-weighted
 # hemisphere, short rays only. Materials carry fine AO and signed curvature.
 q=v[t];ns=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 ns/=np.linalg.norm(ns,axis=1)[:,None]
 n=np.repeat(ns,3,axis=0)
 pts=q.reshape(-1,3)
 ids,ix,back=np.unique(np.column_stack([pts,n.round(1)]),axis=0,return_index=True,return_inverse=True)
 radius=.52
 w=np.zeros(len(ix),'f')
 samples=8
 for j,k in enumerate(ix):
  d=Vector(n[k]);org=Vector(pts[k])+d*.008
  u=d.orthogonal().normalized();b=d.cross(u)
  r=0
  for l in range(samples):
   a=l*2.4+1.80*(j%13);s=math.sqrt((l+.45)/samples)
   direction=(u*math.sin(a)+b*math.cos(a))*s+d*math.sqrt(1-s*s)
   h=top.ray_cast(org,direction,radius)[3]
   if h!=None:r+=1-h/radius
  w[j]=1-r*(.66/samples)
 return w[back.ravel()]
def seated(v,t,start):
 # Find the rear skins of rolled stock that sit flush on the structure.
 # Only cull if the entire inset triangle is on the mating face.
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 tree=BVHTree.FromPolygons(v.tolist(),t[:start].tolist(),all_triangles=True)
 q=v[t[start:]];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
 keep=np.ones(len(t),bool)
 for i in np.where(abs(n).max(axis=1)>.99999)[0]:
  normal=Vector(n[i]);center=q[i].mean(axis=0)
  def meets(x):
   _,target,face,dist=tree.ray_cast(Vector(x)-normal*.003,normal,.004)
   return target is not None and normal.dot(target)<-.998 and abs(dist-.003)<.0001
  if meets(center) and all(meets(center*.01+p*.99) for p in q[i]):
   keep[i+start]=False
 print('Flush rear skins removed',len(keep)-keep.sum(),flush=True)
 return keep
