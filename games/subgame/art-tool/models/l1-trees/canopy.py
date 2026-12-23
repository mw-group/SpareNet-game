"""Sculpt as a soft union, resample the zero surface, and reduce it with
regularised plane quadrics. Branch sockets share the actual crown boundary."""
from math import sin,cos,pi,tau,atan2
import numpy as np

def norm(a):
 return np.linalg.norm(a,axis=-1)
def normalized(a):
 return a/np.maximum(norm(a)[...,None],1.e-10)
def smooth(a,b,w):
 return np.minimum(a,b)-np.maximum(w-abs(a-b),0)**2/(4*w)
def field(kind,p,details=True):
 # centers, radii, tilt of the crown's lobes
 if kind=='oak':
  lobes=[(-1.33,.24,3.63,1.14,1.18,1.04,.13),
         (.03,-1.04,3.97,1.34,1.12,1.11,.17),
         (1.33,-.17,3.82,1.16,1.29,1.11,-.10),
         (.45,1.10,3.70,1.39,1.13,1.04,-.16),
         (-.33,.11,4.60,1.71,1.56,1.18,-.15)]
  seam=.129
 elif kind=='birch':
  lobes=[(-.70,.17,3.66,.76,.90,.82,.17),
         (.55,-.16,4.02,.84,.95,1.00,.16),
         (-.07,.05,4.97,1.12,1.09,1.06,-.20)]
  seam=.091
 else:
  lobes=[(3.30,-.52,8.91,2.09,2.12,1.87,-.11),
         (1.94,2.64,9.26,2.31,2.35,1.98,-.15),
         (-1.52,2.87,8.86,2.35,2.27,1.88,.14),
         (-3.35,.37,8.97,2.10,2.37,1.91,.14),
         (-2.11,-2.48,8.73,2.14,2.39,1.74,.13),
         (1.02,-2.98,9.18,2.41,2.13,1.98,-.17),
         (-.89,-.21,10.27,3.20,3.36,2.15,.12),
         (1.49,.42,10.02,2.70,3.24,1.95,-.22)]
  seam=.267
 d=999.
 for k,(x,y,z,w,l,h,a) in enumerate(lobes):
  upper=k>={'old':6,'oak':4,'birch':2}[kind]
  if kind=='old':
   if upper:
    z+=.55 if k==6 else .26
    h*=1.06;w*=.843;l*=.89
   else:
    h*=.93
    x*=1.097;y*=1.107
    z+=.27*cos(3.1*k)
  elif kind=='oak':
   if upper:
    z+=.44;w*=.87;l*=.94
   else:
    x*=1.11;y*=1.12
    z+=.16*sin(k*2.3-.8)
  else:
   if upper:z+=.084;w*=.883;l*=.94
   else:x*=1.075;z+=.149*(k-.5);h*=.975
  X,Y,H=(p-[x,y,z]).T
  X,H=cos(a)*X+sin(a)*H,cos(a)*H-sin(a)*X
  Y=Y+H*(.134*cos(3*k))
  f=(np.sqrt((X/w)**2+(Y/l)**2+(H/h)**2)-1)*h
  if details and not (upper and kind!='old'):
   # Small lobes follow the big ones, tilted to a drooping accent tip.
   count=7 if kind=='old' else 4
   for j in range(count):
    t=(j+.18*sin(2*j+k))*tau/count+k*1.744
    dip=-.095+.295*sin(2.7*j+2.4*k)
    R=(.776 if kind=='old' else .662)+.076*sin(3.944*j+k)
    rad=.422+.062*cos(3*j+1.557*k)
    dh=H/h-dip
    u=(X/w-(R-.051*dh)*cos(t))
    v=(Y/l-(R-.051*dh)*sin(t))
    sub=(np.sqrt(u*u+v*v+(dh*.95)**2)-rad)*h
    f=smooth(f,sub,seam*.79)
   if kind=='old' and not upper:
    for j in range(5):
     t=j*tau/5+k*.947
     r=.56+.09*sin(j*5+k)
     sub=(np.sqrt((X/w-r*cos(t))**2+(Y/l-r*sin(t))**2+(H/h-.457-.095*sin(4*j+k))**2)-.484)*h
     f=smooth(f,sub,seam)
  d=smooth(d,f,seam)
 # Keep the center solid even where the low foliage hangs down.
 if kind=='old':
  x,y,z=p.T
  d=smooth(d,np.sqrt(x*x+y*y+((z-8.91)*1.6)**2)-2.623,.45)
 return d
def surface(n,detail=True):
 step={'old':.278,'oak':.192,'birch':.132}[n]*(1 if detail else 1.6)
 ranges={'old':(7.,7.,5.6,13.55),'oak':(3.35,3.28,1.83,6.43),'birch':(2.1,2.1,2.34,6.6)}
 x,y,b,t=ranges[n]
 X,Y,Z=np.mgrid[-x:x:step,-y:y:step,b:t:step]
 P=np.stack([X,Y,Z],axis=-1).reshape(-1,3)
 f=field(n,P,detail)
 grid=f.reshape(X.shape)
 f=(grid*.7+.05*sum(np.roll(grid,i,j) for i in (-1,1) for j in range(3))).ravel()
 a,c,d=X.shape
 assert (f.reshape(X.shape)[[0,-1]]>0).all()
 A,B,C=np.mgrid[:a-1,:c-1,:d-1]
 origin=np.ravel_multi_index((A,B,C),X.shape).ravel()
 axis=np.array([c*d,d,1])
 verts=np.array([[i>>j&1 for j in range(3)] for i in range(8)])@axis
 # Resolve diagonal sign ambiguities in lattice squares before meshing.
 for _ in range(8):
  changes=0
  for j in range(3):
   base=origin[:,None]+np.array([0,axis[j],axis[(j+1)%3],axis[j]+axis[(j+1)%3]])
   a,b1,c1,d1=(f[base]<0).T
   cells=base[(a==d1)&(b1==c1)&(a!=b1)]
   if len(cells):
    k=cells[np.arange(len(cells)),np.argmin(abs(f[cells]),1)]
    f[k]=-np.sign(f[k])*.16*step
    changes+=len(cells)
  if not changes:break
 sign=f<0
 sample=sign[origin[:,None]+verts]
 origin=origin[sample.any(1)&~sample.all(1)]
 index=np.full(len(f),-1)
 index[origin]=np.arange(len(origin))
 Q=np.zeros((len(origin),3));weight=np.zeros(len(Q))
 faces=[]
 for j,e in enumerate(axis):
  u,v=axis[(j+1)%3],axis[(j+2)%3]
  for shift in [0,u,v,u+v]:
   base=origin+shift
   sel=sign[base]!=sign[base+e]
   l=base[sel]
   alpha=(f[l]/(f[l]-f[l+e]))[:,None]
   Q[sel]+=P[l]+alpha*(P[l+e]-P[l])
   weight[sel]+=1
   if shift:continue
   quads=index[l[:,None]-np.array([0,u,u+v,v])]
   quads[~sign[l]]=quads[~sign[l],::-1]
   faces.append(quads)
 Q/=weight[:,None]
 F=np.concatenate(faces)
 assert F.min()>=0
 sel=norm(Q[F[:,0]]-Q[F[:,2]])>norm(Q[F[:,1]]-Q[F[:,3]])
 F[sel]=np.roll(F[sel],1,1)
 return Q,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def reduce(P,F,target):
 # Each collapse has an exclusive one-ring. Keep contractions near a
 # tangent-plane solution, discouraging extremely long and thin faces.
 Q=np.zeros((len(P),4,4))
 A,B,C=P[F].transpose(1,0,2)
 N=np.cross(B-A,C-A);ar=norm(N);N=normalized(N)
 plane=np.column_stack([N,-(N*A).sum(1)])
 blocks=plane[:,:,None]*plane[:,None,:]*np.sqrt(ar[:,None,None])
 for i in F.T:np.add.at(Q,i,blocks)
 for loop in range(130):
  left=(len(F)-target)//2
  if left<=0:break
  ed=F[:,[0,1,1,2,2,0]].reshape(-1,2)
  a,b=ed[ed[:,0]<ed[:,1]].T
  mid=.5*(P[a]+P[b])
  q=Q[a]+Q[b]
  G=q[:,:3,:3];r=q[:,:3,3]
  w=.045*np.trace(G,axis1=1,axis2=2)[:,None]+1.e-8
  delta=np.linalg.solve(G+w[:,:,None]*np.eye(3),(-r-(G@mid[:,:,None])[:,:,0])[:,:,None])[:,:,0]
  X=mid+delta
  cost=np.einsum('ij,ij->i',X,(G@X[:,:,None])[:,:,0]+2*r)+q[:,3,3]
  cost+=w[:,0]*(.135*norm(P[a]-P[b])**2+norm(delta)**2)
  # Vertex stars and link condition
  neighbors=[set() for i in range(len(P))]
  for i,j in ed.tolist():neighbors[i].add(j)
  busy=set();take=[]
  for idx in np.argsort(cost):
   i,j=int(a[idx]),int(b[idx])
   if i in busy or j in busy:continue
   if len(neighbors[i]&neighbors[j])!=2:continue
   take.append(idx)
   busy.update(neighbors[i]);busy.update(neighbors[j])
   if len(take)>=left:break
  if not take:raise ValueError('non-manifold crown')
  i,j=a[take],b[take]
  new=np.arange(len(P));new[j]=i
  P[i]=X[take];Q[i]+=Q[j]
  F=new[F]
  F=F[(F!=np.roll(F,1,axis=1)).all(axis=1)]
 ids,T=np.unique(F,return_inverse=True)
 return P[ids],T.reshape(-1,3)
def relax(P,F,t):
 e=F[:,[0,1,1,2,2,0]].reshape(-1,2)
 Q=np.zeros_like(P)
 np.add.at(Q,e[:,0],P[e[:,1]])
 return P+t*(Q/np.bincount(e[:,0])[:,None]-P)
def crown(n,target,far=False):
 P,F=surface(n,not far)
 P,F=reduce(P,F,target)
 if not far:
  P=relax(P,F,.335)
  P=relax(P,F,.21)
  P=relax(P,F,-.19)
  X,Y,Z=P.T
  height={'old':11.2,'oak':5,'birch':5.48}[n]
  Z+=np.maximum(0,Z-height)*.081*np.sin(2.9*X/({'old':3,'oak':1.5,'birch':1}[n])+.37*Y)
  # Lift the valleys between boughs and round each exposed belly.
  a=np.arctan2(Y,X)
  r=np.hypot(X,Y)
  if n=='old':
   l=np.clip((11.77-Z)/1.94,0,1)*np.clip((r-1.97)/1.93,0,1)
   b=np.cos(6*(a+.13)+.27*np.sin(a*3+.61))
   w=1+l*(.059*b+.026*np.sin(12*a+.33*Z)+.018*np.sin(9*a-.828))
   dz=.286*np.sin(3*a+1.92)+.137*np.cos(4*a-.22)
   Z+=l*(dz-.31*b*np.clip((8.98-Z)/1.64,0,1))
   Z+=.15*np.cos(X*1.29+Y*.47)*np.clip(Z-10.87,0,1)
   X*=w;Y*=w
  if n=='oak':
   l=np.clip((5.49-Z)/1.45,0,1)*np.clip((r-.63)/1.14,0,1)
   b=np.cos(4*(a+.17))
   w=1+l*(.077*b+.031*np.sin(7*a+1.55*Z))
   dz=.13*np.sin(a*2.34+2.7)+.16*np.cos(a*3-.23)
   Z+=l*(dz-.14*b*np.clip((3.9-Z)/.95,0,1))
   X*=w;Y*=w
   # Domed apex with the high point off centre.
   r2=((X+.31)/1.53)**2+((Y-.10)/1.49)**2
   f=np.clip((Z-4.97)/.66,0,1)
   Z[:]=Z*(1.-f)+f*(5.27+1.14*np.sqrt(np.maximum(0,1.-r2)))
 # Set the silhouette extents from the path collider, independently of
 # the amount of smoothing or reduction.
 bottom,top={'oak':([-2.54,-2.24,2.56],[2.52,2.34,5.80]),
             'birch':([-1.475,-1.137,2.835],[1.403,1.178,6.041]),
             'old':([-5.443,-5.244,6.858],[5.468,5.223,12.521])}[n]
 P=bottom+(P-P.min(0))/np.ptp(P,axis=0)*(np.array(top)-bottom)
 # Trim the outer corners and pull the crown's high point off centre.
 if n=='oak':
  for before,after in [
   ((-2.54,.44,2.73),(-2.29,.42,2.914)),((-2.48,.64,3.33),(-2.54,.58,3.381)),
   ((-1.93,.87,3.90),(-2.17,.86,3.966)),((-1.29,.26,5.49),(-1.412,.28,5.245)),
   ((-.6,.24,5.8),(-.401,.19,5.80)),((.34,-.01,5.76),(.315,-.055,5.669)),
   ((.72,.41,5.58),(.818,.42,5.396)),((-.38,.80,5.72),(-.38,.765,5.618)),
   ((.23,.67,5.71),(.195,.713,5.572)),((-.23,-2.22,4.18),(-.19,-2.082,4.258))]:
   k=norm(P-before).argmin()
   if norm(P[k]-before)<.048:P[k]=after
 if n=='birch':
  X,Y,Z=P.T
  X+=np.clip((-1.18-X)*1.85,0,1)*np.clip(3.38-Z,0,.4)
  Y-=np.clip(Y-.8,0,.4)*np.clip(3.58-Z,0,.6)
 return P,F

def socket(s,arms,n):
 mat={'old':'gold','birch':'birch','oak':'oak'}[n]
 target={'old':2200,'birch':270,'oak':340}[n]-len(s.f)-sum(map(len,arms.values()))
 P,F=crown(n,target)
 ids=[s.pt(q) for q in P]
 # Cut a star under each lobe, then sew in the open branch ring.
 used=set()
 start=len(s.f)
 for branch in arms.values():
  mid=np.mean([s.p[i] for i in branch],0)
  weight=norm((P-mid)*[1,1,.86])
  for k in np.argsort(weight):
   if k in used:continue
   remove=(F==k).any(1)
   fan=F[remove]
   cycle={int(row[(i+2)%3]):int(row[(i+1)%3]) for row in fan for i in range(3) if row[i]==k}
   if not cycle or len(set(cycle)&used)>2:continue
   break
  ring=[next(iter(cycle))]
  while len(ring)<len(cycle):ring.append(cycle[ring[-1]])
  used.update(ring)
  F=F[~remove]
  # Match the rim start by direction about the limb.
  center=P[ring].mean(0)
  u=s.p[branch[0]]-mid
  m=int(np.argmax(normalized(P[ring]-center)@u))
  rim=[ids[i] for i in ring[m:]+ring[:m]]
  # Raise each arm right up to the underside of its own cluster.
  lift=np.clip(center[2]-mid[2]-(.27 if n=='old' else .36),0.,.5)
  for i in branch:
   s.p[i][2]+=lift
   if n=='birch':
    s.p[i][:2]+=0.83*(P[k,:2]-mid[:2])
    s.p[i][2]-=0.121
  s.bridge(branch,rim,mat,1,.83)
 for f in F:
  s.face([ids[i] for i in f],mat,[(0,0),(1,0),(0,1)])
 shade(s,start,mat,n)
def tint(P,F,n):
 # Wrap diffuse key light and cool underside into a scalar coordinate on
 # the painting. Include occlusion measured against the surrounding crown.
 A,B,C=P[F].transpose(1,0,2)
 area=np.cross(B-A,C-A)
 normal=normalized(area)
 K=np.zeros_like(P);count=np.zeros(len(P));smooth=np.zeros_like(P)
 for i in F.T:
  np.add.at(K,i,normal*norm(area)[:,None]**.46)
  np.add.at(count,i,1)
 N=normalized(K)
 for j,i in enumerate(F.T):np.add.at(smooth,i,N[F[:,j-1]])
 N=normalized(.73*N+.27*smooth/count[:,None])
 h=(P[:,2]-P[:,2].min())/np.ptp(P[:,2])
 light=N@normalized(np.array([-.46,-.27,1]))
 # Soft inter-cluster occlusion
 oc=np.zeros_like(h)
 for j in range(0,len(P),128):
  v=P[None]-P[j:j+128,None]
  r=norm(v)
  oc[j:j+128]=np.max((normalized(v)*N[j:j+128,None]).sum(2)/(1+1.6*r/np.ptp(P[:,2])),1)
 return np.clip(.452-.298*light+.324*(.49-h)+.466*oc,.016,.993)
def unwrap(P,F,v,mat,tiles):
 from layout import rects,pad
 x,y,w,h=rects[mat];w-=2*pad+1;h-=2*pad+1
 A,B,C=P[F].transpose(1,0,2)
 N=normalized(np.cross(B-A,C-A))
 # V goes from sun to shade. Derive the in-plane perpendicular for U.
 grad=(P[F[:,1]]-P[F[:,0]])*(v[F[:,2]]-v[F[:,0]])[:,None]-(P[F[:,2]]-P[F[:,0]])*(v[F[:,1]]-v[F[:,0]])[:,None]
 directions=normalized(grad)
 slope=norm(grad)*h/np.maximum(1.e-7,norm(np.cross(B-A,C-A)))
 desired=np.clip(.71*slope+43,112,184)
 small=mat.startswith('l')
 if small:desired[:]=14
 # Continuous folded strips. Relax U in the tangent plane so it follows
 # the contours of the painted light. There are no cut edges in a crown.
 phi=np.arctan2(P[:,1],P[:,0])
 repeat={'oak':10,'gold':26,'birch':8}.get(mat,4)
 u=w*abs(((phi/tau*repeat+1.74)%2)-1)
 ref=u.copy()
 dx=P[F]-P[F].mean(1)[:,None]
 target=np.einsum('fij,fj->fi',dx,directions)*np.clip(.65*slope+69,114,185)[:,None]
 if small:target*=.11
 edge=np.roll(P[F],-1,1)-np.roll(P[F],1,1)
 wt=1/np.maximum(.001,norm(edge))**.6
 den=np.bincount(F.ravel(),wt.ravel())
 for step in range(48):
  middle=u[F].mean(1)[:,None]
  sign=np.where(((u[F]-middle)*target).sum(1,keepdims=True)<0,-1.,1.)
  ideal=middle+sign*target
  val=np.bincount(F.ravel(),(wt*ideal).ravel())/den
  u=np.clip(.95*val+.05*ref,.05,w-.05)
 # Local/global rigid relaxation. For every triangle solve for the
 # nearest reflection or rotation in the texture plane, then average
 # the proposals on its shared vertices. Keep shadow contours pinned.
 uv=np.stack([u,v*h],-1)
 limits=np.array([w,h])
 tangent=normalized(B-A)
 normal2=np.cross(N,tangent)
 flat=dx@np.stack([tangent,normal2],2)
 ar=norm(np.cross(B-A,C-A))
 scale=np.clip(111+.34*slope,132,178)[:,None,None]
 if small:scale[:]=15
 base=uv.copy()
 for k in range(52):
  part=uv[F]
  center=part.mean(1,keepdims=True)
  cur=part-center
  cov=flat.transpose(0,2,1)@cur
  # closed-form 2x2 polar decomposition, including mirrored islands
  a,b,c,d=cov.reshape(-1,4).T
  sig=np.where(a*d>b*c,1.,-1.)
  cos0=a+sig*d;sin0=b-sig*c
  inv=1./np.maximum(1.e-12,np.hypot(cos0,sin0))
  Q=np.stack([cos0,sin0,-sig*sin0,sig*cos0],1).reshape(-1,2,2)*inv[:,None,None]
  aim=center+(flat@Q)*scale
  val=np.stack([np.bincount(F.ravel(),(wt*aim[:,:,l]).ravel())/den for l in range(2)],1)
  uv=np.clip(val+(base-val)*[.025,.25],.1,limits-.1)
 if not small:
  # A second projection pass bounds local anisotropy on the shared chart.
  # Even in nearly solid shadow the UV triangle must have positive area.
  inv=np.linalg.pinv(flat)
  for j in range(36):
   grad=inv@uv[F]
   L,D,R=np.linalg.svd(grad)
   err=(flat@L)*(np.clip(D,83,192)-D)[:,None,:]@R
   force=np.stack([np.bincount(F.ravel(),(wt*err[:,:,l]).ravel())/den for l in range(2)],1)
   uv=np.clip(uv+1.22*force,.14,limits-.14)
  # Release only isolated corners constrained by both texture borders.
  UV=uv[F].copy()
  L,D,R=np.linalg.svd(inv@UV)
  bad=D[:,1]<D[:,0]*.39
  fix=((flat@L)*np.clip(D,96,185)[:,None,:])@R
  offset=np.clip(UV.mean(1),-fix.min(1),limits-fix.max(1))
  UV[bad]=fix[bad]+offset[bad,None]
 else:UV=uv[F]

 UV+=(x+pad+.5,y+pad+.5)
 UV/=1024;UV[:,:,1]=1.-UV[:,:,1]
 return UV.tolist()
def shade(s,start,mat,n):
 ids,F=np.unique(s.f[start:],return_inverse=True)
 P=np.asarray(s.p)[ids];F=F.reshape(-1,3)
 v=tint(P,F,n)
 s.uv[start:]=unwrap(P,F,v,mat,1)
