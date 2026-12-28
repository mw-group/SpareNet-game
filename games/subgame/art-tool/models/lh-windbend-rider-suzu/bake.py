def ao_bake(rays=60):
 # bake environment occlusion once per smooth corner and interpolate across charts
 tree=BVHTree.FromPolygons(P,[r for n,r,u in F],all_triangles=True)
 if 'check' in args:
  cross=Counter()
  for i,j in tree.overlap(tree):
   if i<j and not set(F[i][1])&set(F[j][1]):cross[tuple(sorted([F[i][0],F[j][0]]))]+=1
  print('Intersections',cross)
 z=np.linspace(-.98,.98,rays)
 dr=np.array([np.cos(np.arange(rays)*2.4)*np.sqrt(1-z*z),np.sin(np.arange(rays)*2.4)*np.sqrt(1-z*z),z]).T
 dirs=[Vector(v) for v in dr]
 memo={}
 def factor(i,n):
  key=(i,*n)
  if key in memo:return memo[key]
  val=tot=0
  pos=Vector(V[i]+n*2)
  for w,dv in zip(dr@n,dirs):
   if w<.02:continue
   loc,_,index,dist=tree.ray_cast(pos,dv,310)
   if loc is not None:val+=w*(1-dist/310)**2
   tot+=w
  memo[key]=val/max(.01,tot)
  return memo[key]
 return np.array([[factor(i,a) for i,a in zip(f[1],norm)] for f,norm in zip(F,NS)])
ao=ao_bake(88)
def bake():
 # interpolate position, normal, occlusion and local chart coordinates at texel centres
 pix={}
 for i,(name,ix,u) in enumerate(F):
  a,b,c=coord(name,u)*2;lo=np.floor(np.minimum(np.minimum(a,b),c)).astype(int);hi=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
  yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
  x=xx.ravel()+.5-a[0];y=yy.ravel()+.5-a[1]
  b=b-a;c=c-a;det=b[0]*c[1]-b[1]*c[0]
  if abs(det)<1.e-7: print('bad uv',name);continue
  g=(c[1]*x-c[0]*y)/det;h=(b[0]*y-b[1]*x)/det
  sel=(g>=-1e-6)&(h>=-1e-6)&(g+h<=1.000001)
  bary=np.stack([1-g-h,g,h],1)[sel]
  pix.setdefault(name,[]).append(np.column_stack((yy.ravel()[sel],xx.ravel()[sel],bary@np.column_stack((u,V[list(ix)],NS[i],ao[i])))))
 im=np.zeros((2048,2048,3),np.float32);filled=np.zeros((2048,2048),bool)
 for name,pts in pix.items():
  pts=np.concatenate(pts).astype(np.float32)
  yy,xx=pts[:,:2].astype(int).T
  norm=pts[:,7:10]
  norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),.001)
  im[yy,xx]=paint(name,pts[:,2:4],pts[:,4:7],norm,pts[:,10])
  filled[yy,xx]=True
 im=im.reshape(1024,2,1024,2,3).sum((1,3))
 weight=filled.reshape(1024,2,1024,2).sum((1,3))
 filled=weight>0
 im/=np.maximum(1,weight)[:,:,None]
 for it in range(16):
  was=filled.copy()
  for d in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
   iy,ix=np.where(~filled&np.roll(was,d,axis=(0,1)))
   im[iy,ix]=im[(iy-d[0])%1024,(ix-d[1])%1024]
   filled[iy,ix]=True
 np.clip(im[::-1]+.5,0,255).astype(np.uint8).tofile('tmp/tex.raw')
 subprocess.run(['/opt/homebrew/bin/python3','-c','from PIL import Image; Image.frombytes("RGB",(1024,1024),open("tmp/tex.raw","rb").read()).save("tmp/suzu.jpg",quality=98,subsampling=0)'],check=True)
faceimg=bpy.data.images.load(D+'/face.png')
faceimg.colorspace_settings.name='Non-Color'
pixels=np.empty(len(faceimg.pixels),np.float32)
faceimg.pixels.foreach_get(pixels)
facepaint=pixels.reshape(faceimg.size[1],faceimg.size[0],4)[:,:,:3]*255
exec(open('paint.py').read())
bake()
