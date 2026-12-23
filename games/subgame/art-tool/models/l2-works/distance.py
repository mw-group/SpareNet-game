from geom import *
import paint
from gallery import view
projections={}
def bake(mesh,k,box,angle,limits,exclude=()):
 # Unlit orthographic colour bake from the actual triangles into the LOD patch.
 x,y,X,Y=box
 w,h=(X-x-8)*2,(Y-y-8)*2
 u0,v0,u1,v1=limits
 rr=view(angle,0)
 def project(points):
  q=points@rr.T
  return np.column_stack(((q[:,0]-u0)/(u1-u0),(v1-q[:,1])/(v1-v0),q[:,2]))
 projections[k]=lambda r:project(r)[:,:2].clip(0,1)
 xyz=project(mesh.xyz)*[w-1,h-1,1]
 rgb=np.zeros((h,w,3),'f')
 depth=np.full((h,w),-1e4)
 for p,t,name in zip(xyz[mesh.tris],mesh.st,mesh.keys):
  if name in exclude:continue
  a,b,c=p
  scale=np.cross(b-a,c-a)[2]
  if scale>=-1e-6:continue
  x0,y0=np.maximum(0,np.ceil(p.min(0)[:2])).astype(int)
  x1,y1=np.minimum([w,h],np.floor(p.max(0)[:2])+1).astype(int)
  if x1<=x0 or y1<=y0:continue
  v,u=np.mgrid[y0:y1,x0:x1]
  l=((u-a[0])*(c[1]-a[1])-(v-a[1])*(c[0]-a[0]))/scale
  m=((v-a[1])*(b[0]-a[0])-(u-a[0])*(b[1]-a[1]))/scale
  z=a[2]+l*(b[2]-a[2])+m*(c[2]-a[2])
  mask=(l>=-1e-6)&(m>=-1e-6)&(l+m<=1.000001)&(z>depth[v,u])
  st=(1024*(t[0]+l[mask,None]*(t[1]-t[0])+m[mask,None]*(t[2]-t[0]))).astype(int)
  depth[v[mask],u[mask]]=z[mask]
  rgb[v[mask],u[mask]]=paint.atlas[st[:,1],st[:,0]]
 # Extend silhouette colours for bilinear filtering
 known=depth>-1e4
 for i in range(45):
  if known.all():break
  fill=np.zeros_like(rgb);count=np.zeros_like(known,dtype=int)
  for dy,dx in [(1,0),(-1,0),(0,1),(0,-1)]:
   m=np.roll(known,(dy,dx),(0,1))
   if dx:m[:,0 if dx>0 else -1]=False
   if dy:m[0 if dy>0 else -1,:]=False
   m&=~known
   fill+=np.roll(rgb,(dy,dx),(0,1))*m[:,:,None]
   count+=m
  rgb+=fill/np.maximum(1,count[:,:,None]);known|=count>0
 rgb[~known]=[85,83,106]
 img=rgb.reshape(h//2,2,w//2,2,3).mean((1,3))
 padded=np.pad(img,((2,2),(2,2),(0,0)),'edge')
 blur=sum(padded[j:j+h//2,i:i+w//2] for j in range(5) for i in range(5))/25
 paint.put(k,box,img+.74*(img-blur))
def projface(p,k):
 face(p,k,projections[k](p))
def minefar(src):
 m=Mesh('mouth-far',110)
 for k,angle,x,y,u,X in [('front',0,512,760,-6.01,6.01),('back',180,512,892,-6.01,6.01),('right',90,710,760,-1.62,4.52),('left',-90,710,892,-4.52,1.62)]:
  bake(src,k,(x,y,x+(198 if x==512 else 100),y+132),angle,(u,-1.34,X,6.74),('edge','iron') if x==710 else ())
 levels=[
 [(2,-.70,-1.3),(5.72,-1.49,-1.3),(5.84,1.39,-1.3),(3.93,4.15,-1.3),(-3.94,4,-1.3),(-5.85,1.23,-1.3),(-5.61,-1.55,-1.3),(-2,-.70,-1.3)],
 [(2,-.70,1.82),(5.70,-1.21,1.702),(5.84,1.34,1.493),(4.47,3.895,1.938),(-4.515,3.689,1.914),(-5.83,1.20,1.75),(-5.667,-1.496,1.254),(-2,-.70,1.82)],
 [(1.967,-.756,3.92),(4.23,-.275,3.388),(4.613,2.29,3.85),(3.517,3.999,4.165),(-3.572,3.936,3.895),(-4.587,2.093,3.651),(-4.082,-.412,3.345),(-2.06,-.676,3.58)],
 [(1.36,-.03,5.05),(3.418,.343,4.63),(3.533,2.28,4.776),(1.66,4.369,5.236),(-1.45,4.326,5.123),(-3.586,2.96,4.604),(-3.677,.286,4.158),(-1.834,.14,4.938)],
 [(.812,1.314,6.277),(1.904,1.768,5.844),(2.028,2.54,5.806),(.811,3.55,6.29),(-.92,3.64,6.16),(-1.471,2.668,5.997),(-1.505,1.707,5.83),(-.618,1.32,6.37)]]
 for j,(a,b) in enumerate(zip(levels,levels[1:])):
  for i,k in enumerate(['front','right','right','back','left','left','front','front']):
   if i==7 and j==0:continue
   if j==3 and i==2:k='back'
   if j==3 and i==4:k='back'
   n=(i+1)%8
   projface([a[i],a[n],b[n],b[i]],k)
 face(levels[0][::-1],'shade',proj(levels[0][::-1],(0,1)))
 c=(.095,2.37,6.68)
 for i in range(8):
  f=[levels[4][i],levels[4][(i+1)%8],c]
  projface(f,['front','right','back','back','back','left','front','front'][i])
 # Rail roots are actual holes in this face, capped at the far ends.
 loops=[[levels[0][-1],levels[0][0],levels[1][0],levels[1][-1]]]
 for x in [-.45,.45]:
  a=A([(x+u,-.7,v) for u,v in [(-.05,.039),(.05,.039),(.05,.16),(-.05,.16)]])
  b=a-[0,2.6,0]
  connect(a,b,band('iron',repeat=2));cap(b,'iron',False,(0,2))
  loops.append(a[::-1])
 vs=np.concatenate(loops)
 ts=mathutils.geometry.tessellate_polygon([[mathutils.Vector((x,z,0)) for x,y,z in seq] for seq in loops])
 for t in ts:
  p=vs[list(t)]
  if np.cross(p[1]-p[0],p[2]-p[0])[1]>0:p=p[::-1]
  projface(p,'front')
 return m
def gatefar(src):
 m=Mesh('gatepost-far',60)
 bake(src,'arch',(810,760,917,892),0,(-2.36,-1.07,2.36,5.21))
 bake(src,'reverse',(810,892,917,1024),180,(-2.36,-1.07,2.36,5.21))
 outline=[(-1.973,-1.042,.667),(-.93,-1.042,.663),(-1.032,3.647,.619),(-.943,4.237,.659),(.943,4.237,.659),(1.001,3.67,.612),(.947,-1.042,.671),(1.971,-1.042,.671),(1.907,4.287,.653),(2.287,4.38,.78),(2.288,4.88,.746),(1.739,5.117,.734),(-1.791,5.135,.729),(-2.302,4.903,.746),(-2.286,4.393,.762),(-1.926,4.252,.654)]
 a,b=[A([(x,s*d,z) for x,z,d in outline]) for s in [-1,1]]
 projface(a,'arch');projface(b[::-1],'reverse')
 for i in range(len(a)):
  j=(i+1)%len(a)
  f=A([a[i],b[i],b[j],a[j]])
  if i in (1,5,7,15):
   face(f,'arch',[(.09 if r[1]<0 else .268,(5.21-r[2])/6.28) for r in f])
  else:face(f,'top' if i in (10,11,12) else 'slate',rect(0,1,1,0))
 return m
def cranefar(src):
 m=Mesh('crane-far',60)
 bake(src,'jenny',(917,760,1024,892),90,(-3.57,-.18,1.09,5.07))
 bake(src,'lifter',(917,892,969,1024),0,(-1.03,-.18,1.03,5.07))
 # Triangular sections round the opening, reducing the cost of keeping
 # both the negative space and the squared-off suspended stone.
 side=[(-.998,.012,.998),(.998,.012,.998),(.208,.381,.188),(.168,5.01,.164),(-3.186,4.984,0),(-3.038,4.676,.094),(-.292,1.484,.213),(-.175,.381,.188)]
 a,b=[A([(s*d,y,z) for y,z,d in side]) for s in (1,-1)]
 A0,B0,C0=[(0,-.213,4.633),(0,-2.590,4.616),(0,-.20,2.105)]
 for r,rev in [(a,False),(b,True)]:
  for ids in [[0,1,2,7],[7,2,3,A0,C0,6],[3,4,5],[3,5,B0,A0],[5,6,C0,B0]]:
   f=A([r[t] if isinstance(t,int) else t for t in ids])
   projface(f[::-1] if rev else f,'jenny')
 for i in range(8):
  if i==4:continue
  j=(i+1)%8;f=A([a[i],b[i],b[j],a[j]])
  if i==0:
   for j in range(4):
    face([f[j],f[(j+1)%4],(0,0,-.15)],'shade',[(0,0),(.97,0),(.51,1)])
  elif i==3:face(f[:3],'grain',[(0,.52),(1,.99),(1,0)])
  elif i in [2,6]:face(f,*strip('grain' if i==2 else 'oak'))
  else:face(f,['shade','slate','oak','grain','iron','grain','oak','slate'][i],rect(0,1,1,0))
 def bridge(l,r,k):
  # stitch quads to triangles
  for i in range(3):
   j=(i+1)%3
   face([l[i],l[i+1],r[j],r[i]],k,rect(0,1,.79,0))
  face([l[3],l[0],r[0]],k,[(.34,.21),(.44,.23),(.63,.93)])
 top=A([a[5],a[4],b[5]])
 r=A([(.044,-3.046,2.461),(0,-3.157,2.455),(-.044,-3.046,2.459)])
 connect(top,r,lambda i,f:strip('rope',0,1))
 q=A([(.705,-2.896,2.348),(-.636,-3.485,2.262),(-.715,-3.281,2.262),(.626,-2.698,2.348)])
 bridge(q[::-1],r[::-1],'rope')
 f=q+[0,0,-.718]
 for i in range(4):
  j=(i+1)%4
  p=A([q[i],q[j],f[j],f[i]])
  if i%2:face(p,'slate',rect(0,0,.21,1))
  else:projface(p,'lifter')
 cap(f,'shade')
 return m

def proxy_trims():
 # Reserve a narrow gutter beside the front projection of the derrick
 # for the return faces shared by all three distance meshes.
 for k,y,h in [('iron',892,20),('rope',912,20),('slate',932,26),('top',958,24),('oak',982,23),('shade',1005,19)]:
  xy,wh=paint.tiles[k]
  x0,y0=xy.astype(int)
  x1,y1=(xy+wh+1).astype(int)
  paint.put('far-'+k,(969,y,1024,y+h),paint.atlas[y0:y1,x0:x1])
def reduce_uv(m):
 def mapping(k):
  if k in projections:return k
  return 'far-'+('oak' if k=='grain' else k)
 m.faces=[(p,mapping(k),uv) for p,k,uv in m.faces]
