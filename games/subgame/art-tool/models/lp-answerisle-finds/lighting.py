# Soft hemisphere visibility baked at a second-order triangular lattice.
# Rendering stays emission-only. No dynamic lights or AO extension are needed.
def visibility(p,n,tree,r):
 o=Vector(p+n*.00035)
 z=Vector(n)
 total=0.;occluded=0.
 for v in rays:
  cos_theta=v.dot(z)
  if cos_theta<.02:continue
  total+=cos_theta
  dist=tree.ray_cast(o,v,r)[3]
  if dist!=None:occluded+=cos_theta*(1.-(dist/r)**.65)
 return occluded/(total+.001)
rays=[]
for i in range(112):
 z=1-2*(i+.5)/112;r=sqrt(1-z*z)
 rays.append(Vector((r*cos(i*2.39996323),r*sin(i*2.39996323),z)))
def light(target,s,atlas):
 s.fit()
 P=s.v;F=A(s.f)
 T=P[F]
 N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
 N=N/np.linalg.norm(N,axis=1)[:,None]
 V=np.zeros_like(P)
 for j in range(3):np.add.at(V,F[:,j],N)
 V/=np.maximum(.00001,np.linalg.norm(V,axis=1)[:,None])
 tree=BVHTree.FromPolygons(P,F,all_triangles=True)
 radius=min(.45,np.ptp(P,0).max()*.4)
 occ=[visibility(p,v,tree,radius) for p,v in zip(P,V)]
 sides={}
 for i,j,k in F:
  for x,y in [(i,j),(j,k),(k,i)]:
   if (x,y) not in sides:
    h=visibility((P[x]+P[y])*.5,norm(V[x]+V[y]),tree,radius)
    sides[x,y]=sides[y,x]=h
 chosen=s.name
 satin=chosen in ('d-curio','d-glass','can','oranges','d-crab')
 plane=.29 if chosen in ('d-stone','pebble','rock','stump','d-wood','d-glass') else .09
 for face,triangle,normal in zip(F,s.uv,N):
  i,j,k=face
  uv=A([atlas.uv(*q) for q in triangle])*1024
  x0,y0=np.floor(uv.min(0)-2).astype(int)
  x1,y1=np.ceil(uv.max(0)+2).astype(int)
  Y,X=np.mgrid[y0:y1,x0:x1]
  u,v=uv[0];a,b=uv[1]-uv[0];c,d=uv[2]-uv[0]
  det=a*d-c*b
  assert abs(det)>.000001,(chosen,uv)
  Xd=X+.5-u;Yd=Y+.5-v
  l=(d*Xd-c*Yd)/det;m=(a*Yd-b*Xd)/det
  B=np.stack([1-l-m,l,m],-1)
  # Fill cracks around chart cuts with the lighting of the nearest triangle
  BC=clamp(B);BC=BC/BC.sum(-1,keepdims=True)
  offset=BC@uv
  err=(offset[:,:,0]-X-.5)**2+(offset[:,:,1]-Y-.5)**2
  mask=(target[Y,X,3]>err)&(err<6.25)
  if not mask.any():continue
  U=BC[mask]
  p,q,r=U.T
  ao=clamp(p*(2*p-1)*occ[i]+q*(2*q-1)*occ[j]+r*(2*r-1)*occ[k]+4*(p*q*sides[i,j]+q*r*sides[j,k]+r*p*sides[k,i]))
  D=(1-plane)*(U@V[face])+plane*normal
  D=D/np.maximum(np.linalg.norm(D,axis=1)[:,None],.001)
  dx,dy,dz=D.T
  sky=clamp(-.64*dx-.28*dy+.69*dz)
  bounce=clamp(.83*dx+.43*dy+.39*dz)
  tone=5.2*dz+21*sky**1.6+6*bounce**6-11-68*ao**.89
  key=clamp(-.4*dx-.402*dy+.824*dz)
  if chosen in ['d-glass','d-curio']:
   gleam=52*key**52+29*bounce**32
   tone+=9*sky-12
  elif satin:gleam=33*key**24+10*bounce**16
  else:gleam=9*key**14
  target[Y[mask],X[mask],:3]=tone[:,None]*[1.,1.,.83]+gleam[:,None]*[1.,.95,.80]
  target[Y[mask],X[mask],3]=err[mask]
def relight(img,atlas):
 target=np.zeros_like(img);target[:,:,3]=50.
 for s in models.values():light(target,s,atlas)
 original=img[:,:,:3]
 srgb=np.where(original<.0031308,original*12.92,1.055*original**(1/2.4)-.055)
 lit=target[:,:,:3]/255.
 srgb=clamp(srgb+lit*np.where(lit<0,np.sqrt(srgb),.78+srgb*.22))
 img[:,:,:3]=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
