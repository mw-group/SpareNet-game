"""UV space micropolygon sculpt and matched-surface bake.
The full resolution high surface and the retopology share the same developed
coordinates. This lets the bake resolve inside the grooves without a cage
hitting the other side of the mesh. Real distance visibility uses the Blender BVH.
"""
import bpy,math,os,gc
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import model,paint
from paint import rgb,sat,smooth,g,blend

def dot(u,v):return np.einsum('...i,...i->...',u,v)
def unit(a):return a/rgb(np.maximum(1e-7,np.sqrt(dot(a,a))))
def grad(a,i):
 return np.gradient(a,axis=i)
def spread(a,delta,ax):
 i=np.arange(len(a) if ax==0 else a.shape[1])
 return np.take(a,np.clip(i+delta,0,len(i)-1),axis=ax)
def soften(a,r):
 for d in r:
  for k in range(2):
   a=.5*a+.25*(spread(a,d,k)+spread(a,-d,k))
 return a
def loft(P,axis,k,count,rounded):
 # Smooth cubic loft, tangent length limited to avoid overshoot at the
 # stamped hems where the next run is much longer than the radius.
 A=np.moveaxis(P,axis,0)
 x=np.linspace(0,1,count)
 i=np.clip(np.searchsorted(k,x)-1,0,len(k)-2)
 dx=(k[i+1]-k[i]);q=((x-k[i])/dx).astype('f')[:,None,None]
 d=np.diff(A,axis=0)/np.diff(k).astype('f')[:,None,None]
 slope=np.concatenate((d[:1],(d[1:]+d[:-1])*.5,d[-1:]))
 B=A[i]*(1-q)+A[i+1]*q
 f=np.minimum(q,1-q);size=dx.astype('f')[:,None,None]*count
 lim=np.minimum(f,rounded/size)
 w=lim*(1.-lim)
 B+=w*dx.astype('f')[:,None,None]*((slope[i]-d[i])*(1-q)-(slope[i+1]-d[i])*q)
 return np.moveaxis(B,0,axis)
def high(key,info,H):
 h,w=H.shape;px=np.float32(h/(2*info['T'][-1]))
 P=loft(info['P'].astype('f'),0,info['us'],w,px*(3 if key in ['grip','stock'] else .64))
 P=loft(P,1,info['vs'],h,px*(1.6 if key in ['stock','barrel','grip','gas'] else .52)).transpose(1,0,2)
 P=soften(P,[1,1])
 du=grad(P,1);dv=grad(P,0)
 sign=-1 if key in ('tower','blade','earL','carrier') else 1
 N=unit(np.cross(dv,du))*sign
 # high resolution displacement on the rounded form, separating pore scale
 # from the wider curvature so it does not bleach every texel of the paint
 H0=soften(H,[1,1]);H1=H0+.47*(H-H0)
 Q=P+N*rgb(H1)
 U=unit(du);V=unit(dv)
 extra=unit(np.cross(dv+N*rgb(grad(H1,0)),du+N*rgb(grad(H1,1))))*sign
 # normal change in the tangent directions, positive along worn ridges
 def curve(ns,r):
  a=dot(spread(ns,r,1)-spread(ns,-r,1),U)
  b=dot(spread(ns,r,0)-spread(ns,-r,0),V)
  return (a+b)*.5
 curv=curve(N,5)*.62+curve(N,2)*.34+curve(soften(extra,[1,2]),4)*.54
 return Q,extra,curv,px

def sculpt(charts):
 # Store the resolved high samples first. Only a lighter proxy is needed
 # for the long range part of the occlusion integral.
 allV=[];allF=[];off=0;size=0
 for key,item in charts.items():
  if 'P' not in item:continue
  with np.load('tmp/'+key+'.npz') as layers:H=layers['arr_0'].astype('f')
  Q,N,K,px=high(key,item,H);h,w=H.shape;size+=2*(h-1)*(w-1)
  print('high surface',key,w,h,flush=True)
  np.savez('tmp/hi-'+key+'.npz',Q=Q,N=N.astype('f2'),K=K.astype('f2'),px=px)
  step=max(2,int(.71*px))
  X=np.unique(np.r_[np.arange(0,w,step),w-1]);Y=np.unique(np.r_[np.arange(0,h,step),h-1])
  vtx=Q[Y[:,None],X[None,:]].reshape(-1,3)
  a=np.arange(len(vtx)).reshape(len(Y),len(X))[:-1,:-1]
  if key in ('barrel','wood'):
   s=np.interp((X[1:]+X[:-1])*.5/(w-1),item['us'],item['S'])[None,:]
   t=abs(np.interp((Y[1:]+Y[:-1])*.5/(h-1),item['vs'],item['T']))[:,None]
   mask=np.ones(a.shape,bool)
   if key=='wood':
    for c in [198,231,264,297]:mask&=~((abs(s-c)<11)&(abs(t-38)<4.2))
   else:
    for c in [475,482,489]:mask&=~((abs(s-c)<2)&(abs(t-7.8)<2))
   a=a[mask]
  j=a.ravel()+off;d=len(X)
  allF.extend([np.stack((j,j+1,j+d),1),np.stack((j+1,j+d+1,j+d),1)])
  allV.append(vtx);off+=len(vtx)
  del Q,N,K,H
 # original cut returns and cap polygons complete the occluder
 for p in model.parts:
  for key,F in zip(p.key,p.F):
   if 'P' in charts[key]:continue
   allF.append(np.array([[off+F[0],off+F[i-1],off+F[i]] for i in range(2,len(F))]))
  allV.append(p.V);off+=len(p.V)
 V=np.concatenate(allV).astype('f');F=np.concatenate(allF).astype('i')
 print('Microtriangles',size,'visibility proxy',len(F),flush=True)
 np.savez('tmp/rays.npz',V=V,F=F)
def trace(charts):
 with np.load('tmp/rays.npz') as z:
  V=z['V'];F=z['F']
 m=bpy.data.meshes.new('High occlusion surface')
 m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel())
 m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel())
 m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(len(F),dtype='i')*3)
 m.update(calc_edges=True)
 ob=bpy.data.objects.new('High occlusion surface',m);bpy.context.scene.collection.objects.link(ob)
 bpy.context.view_layer.update()
 tree=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m)
 count=28
 disk=[]
 for j in range(count):
  q=(j+.5)/count;a=j*2.399963
  disk.append((math.sqrt(q)*math.cos(a),math.sqrt(q)*math.sin(a),math.sqrt(1-q)))
 def cast(a,b):
  n=Vector(b).normalized();u=n.orthogonal().normalized();v=n.cross(u)
  p=Vector(a)+.34*n;res=0
  for x,y,z in disk:
   r=tree.ray_cast(p,x*u+y*v+z*n,36.)[3]
   if r is not None:res+=1/(1+r*.089)
  return 1.-res/count
 for key,item in charts.items():
  if 'P' not in item:continue
  with np.load('tmp/hi-'+key+'.npz') as data:
   P=data['Q'];N=data['N'].astype('f');px=float(data['px'])
  h,w=P.shape[:2];step=max(3,int(px*1.61))
  X=np.arange(0,w,step);Y=np.arange(0,h,step)
  P=P[::step,::step];N=N[::step,::step]
  ao=np.array([cast(a,b) for a,b in zip(P.reshape(-1,3),N.reshape(-1,3))],'f').reshape(len(Y),len(X))
  np.save('tmp/ao-'+key+'.npy',ao)
  print('visibility',key,ao.min(),ao.mean(),flush=True)
def cage_basis(objects):
 # Loop tangents from MikkTSpace, projected barycentrically in matching UVs.
 buckets={k:[] for k in model.layout}
 for ob in objects:
  m=ob.data;m.calc_tangents()
  uv=np.empty(2*len(m.loops),'f');m.uv_layers.active.data.foreach_get('uv',uv)
  uv=uv.reshape(-1,2)*[4096,-4096]+[-.5,4095.5]
  x=np.empty((len(m.loops),7),'f')
  x[:]=[(*l.normal,*l.tangent,l.bitangent_sign) for l in m.loops]
  x*=np.array([-1,-1,1,-1,-1,1,1],'f')
  t=uv.reshape(-1,3,2);u=t.mean(1)
  for k,(a,b,w,h) in model.layout.items():
   if 'P' not in model.charts[k]:continue
   mask=(u[:,0]>=a-.2)&(u[:,1]>=b-.2)&(u[:,0]<a+w+.2)&(u[:,1]<b+h+.2)
   if mask.any():buckets[k].append((t[mask]-[a,b],x.reshape(-1,3,7)[mask]))
 return buckets

def project(data,n):
 h,w=n.shape[:2]
 result=np.zeros_like(n);result[:,:,2]=1
 # Build a barycentric lookup once for the shared triangular cage.
 basis=np.zeros((h,w,7),'f')
 for triangles,frame in data:
  for tri,f in zip(triangles,frame):
   a,b=np.maximum(0,np.ceil(tri.min(0)-.002).astype(int))
   c,d=np.minimum([w,h],np.floor(tri.max(0)+.002).astype(int)+1)
   if a>=c or b>=d:continue
   (x,y),(r,s),(u,v)=tri
   X=np.arange(a,c,dtype='f')[None,:]-np.float32(x);Y=np.arange(b,d,dtype='f')[:,None]-np.float32(y)
   r-=x;u-=x;s-=y;v-=y;det=r*v-u*s
   if abs(det)<1.e-6: continue
   p=(v*X-u*Y)/det;q=(r*Y-s*X)/det
   ok=(p>=-.001)&(q>=-.001)&(p+q<=1.001)
   basis[b:d,a:c][ok]=f[0]+rgb(p[ok])*(f[1]-f[0])+rgb(q[ok])*(f[2]-f[0])
 N=unit(basis[:,:,:3]);T=basis[:,:,3:6];T=unit(T-N*rgb(dot(N,T)))
 B=np.cross(N,T)*basis[:,:,6:7]
 z=dot(N,n);mask=z>.2
 result[:,:,0]=dot(T,n)*mask;result[:,:,1]=dot(B,n)*mask
 result[:,:,2]=np.where(mask,z,1)
 return unit(result)
def finish(key,info,data):
 with np.load('tmp/'+key+'.npz') as z:
  H,C,R,M,W,D,E=[z[x].astype('f') for x in z.files]
 h,w=H.shape
 if 'P' in info:
  with np.load('tmp/hi-'+key+'.npz') as z:
   N=z['N'].astype('f');curv=z['K'].astype('f');px=float(z['px'])
  normal=project(data,N);del N
  step=max(3,int(px*1.61))
  a=np.load('tmp/ao-'+key+'.npy')
  ao=paint.sample(np.pad(a,((0,1),(0,1)),mode='edge'),np.arange(w,dtype='f')[None,:]/step,np.arange(h,dtype='f')[:,None]/step)
  ao=sat(1-(1-ao)*1.16)
 else:
  px=h/float(info.get('dims',[w/6,h/6])[1])
  dz=soften(H,[1]);du,dv=grad(dz,1)*px,grad(dz,0)*px
  normal=unit(np.stack([-du,dv,np.ones_like(H)],2))
  curv=soften(-(grad(du,1)+grad(dv,0)),[1,2])*1.7
  ao=np.ones_like(H)
 # Short range horizon self-occlusion, down to the actual grain
 for r in [2,6,13]:
  dip=sum(spread(H,r*k,ax)-H for k in [-1,1] for ax in [0,1])*.25
  ao*=1-.32*sat(dip*(px/r))
 ridge=sat((curv-.145)*1.42);valley=sat((-curv-.09)*1.52)
 ao=sat(ao*(1-.29*valley)*(1-.25*sat(D)))
 ismetal=smooth((M-.16)*2.4)
 bare=rgb(153+16*E)*np.array([1.03,1,.925],'f')
 wood=rgb(177+14*E)*np.array([1.10,.707,.38],'f')
 abrasion=sat(W+ridge*sat(.54+E*.64)*(.28+.53*ismetal))
 C=blend(C,blend(wood,bare,ismetal),abrasion)
 C+=rgb((ridge*18-5*valley)*(.86+.33*E))
 # Dirt is strongest on the protected side of a step.
 grit=sat((1-ao)*.85+valley*.36)*sat(E+.16)
 C+=rgb(grit)*np.array([24,14,5],'f')
 C*=rgb((1.-.68*sat(D))*(.39+.61*ao))
 R=R+grit*.26+.086*valley-.163*abrasion*ismetal
 M=M*(1-.44*grit-.28*valley)+abrasion*.14*ismetal
 return [np.clip(C,4,249),sat(normal*.5+.5)*255,np.stack([np.clip(ao,.06,1),np.clip(R,.19,.97),sat(M)],2)*255]

def bake(objects,raster):
 frames=cage_basis(objects)
 sheets=[np.full((4096,4096,3),c,np.uint8) for c in ([47,49,51],[128,128,255],[255,133,142])]
 for key,(x,y,w,h) in model.layout.items():
  print('bake',key,flush=True)
  for a,b in zip(sheets,finish(key,model.charts[key],frames[key])):
   assert np.isfinite(b).all(),key
   a[y-10:y+h+11,x-10:x+w+11]=np.pad(np.rint(b).astype('u1'),((10,10),(10,10),(0,0)),mode='edge')
 for name,a in zip(('base','normal','orm'),sheets):
  im=raster(a,'tmp/'+name+'.jpg')
  bpy.data.images.remove(im)
