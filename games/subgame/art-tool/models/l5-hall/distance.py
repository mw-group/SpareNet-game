"""Orthographic colour transfer from tessellated Blender meshes. Each distant model is one shell."""
from model import Form, F, B, Z, uv, layout, flip, np
from math import ceil, floor
from paint import patch
bounds={'front':('f',9.2,13.32),'arch':('a',3.203,5.1),'wall-high':('h',3.,7.1),'wall-long':('l',3.,3.41),'wall-end':('e',1.6,4.61)}
def transfer(img,m,key,sign,side=False):
 prefix,w,z=bounds[m.name]
 if side:w=2.6;z=6.88
 _,_,W,H=layout[key]
 scale=3
 W=(W-10)*scale;H=(H-10)*scale
 positions=m.points[:,:,[2,1,0] if side else [0,1,2]].astype('d')
 positions[:,:,0]=(positions[:,:,0]/(2*w)+.5)*W-.5
 positions[:,:,1]=(z-positions[:,:,1])/(z+1.005)*H-.5
 positions[:,:,2]*=sign
 buf=np.full((H,W),-999.)
 color=np.zeros((H,W,3),'f')
 # Grid is vectorized inside every triangle and cropped to the triangle's bounding rectangle.
 for tri,uvs in zip(positions,m.tex):
  (a,b,c),(d,e,f),(g,h,i)=tri
  det=(d-a)*(h-b)-(e-b)*(g-a)
  if abs(det)<1e-6:continue
  x=max(0,ceil(min(a,d,g)));y=max(0,ceil(min(b,e,h)))
  X=min(W,floor(max(a,d,g))+1);Y=min(H,floor(max(b,e,h))+1)
  if x>=X or y>=Y:continue
  py,px=np.ogrid[y:Y,x:X]
  t=((px-a)*(h-b)-(py-b)*(g-a))/det
  u=((py-b)*(d-a)-(px-a)*(e-b))/det
  depth=c+(f-c)*t+(i-c)*u
  mask=(t>=-1e-6)&(u>=-1e-6)&(t+u<=1.000001)&(depth>buf[y:Y,x:X])
  if not mask.any():continue
  buf[y:Y,x:X][mask]=depth[mask]
  coord=uvs[0]+t[mask,None]*(uvs[1]-uvs[0])+u[mask,None]*(uvs[2]-uvs[0])
  ix,iy=(coord*1024).astype('i').T
  color[y:Y,x:X][mask]=img[1023-iy,ix]
 good=buf>-990
 for j in range(12):
  for axis,incr in [(0,1),(1,-1),(1,1),(0,-1)]:
   add=(~good)&np.roll(good,incr,axis)
   if add.any():
    color[add]=np.roll(color,incr,axis)[add];good[add]=True
 color[~good]=[180,107,89]
 reduced=color.reshape(H//scale,scale,W//scale,scale,3).mean((1,3))
 # Compensate for the extra bilinear sampling on the lower-resolution projection.
 pad=np.pad(reduced,((1,1),(1,1),(0,0)),mode='edge')
 avg=(pad[2:,1:-1]+pad[:-2,1:-1]+pad[1:-1,:-2]+pad[1:-1,2:])*.25
 patch(img,key,np.clip(reduced+.72*(reduced-avg),0,255))
def bake(m,img):
 prefix,w,z=bounds[m.name]
 transfer(img,m,prefix+'f',1);transfer(img,m,prefix+'b',-1)
 if m.name=='front':
  transfer(img,m,'side',1,True)
  x,y,w,h=layout['vault']
  a=img[y+5:y+h-5,x+5:x+w-5]
  strip=a[np.linspace(0,len(a)-1,50).astype(int)].copy()
  strip[:29]=a[np.linspace(0,len(a)*2-1,198).astype(int)[None,:]%len(a),np.linspace(0,a.shape[1]*2-1,29).astype(int)[:,None]%a.shape[1]]
  x,y,w,h=layout['cap'];src=img[y+5:y+h-5,x+5:x+w-5]
  strip[29:]=src[np.linspace(0,len(src)-1,21).astype(int)[:,None],np.linspace(0,src.shape[1]-1,198).astype(int)[None,:]]
  patch(img,'soffit',strip)
def fa(m,p,s=1):
 name=m.name[:-4];prefix,w,z=bounds[name]
 m.project(p,prefix+('f' if s==1 else 'b'),(0,2),(-w,-1.005,w,z),(0,s,0))
def shallow_wall(name):
 m=Form(name+'-far');prefix,w,z=bounds[name]
 rings=[(-1.005,.59),(1.19,.59)]
 if name=='wall-high':rings.extend([(3.1,.577),(3.2,.696),(3.41,.696),(3.41,.433),(6.81,.433),(6.94,.649),(7.1,.632)])
 else:rings.extend([(z-.34,.566),(z-.24,.695),(z,.695)])
 if name in ('wall-end','wall-high'):rings.pop(1)
 last=None
 for h,d in rings:
  new=[(-w,d,h),(w,d,h),(w,-d,h),(-w,-d,h)]
  if last:
   for i in range(4):
    j=(i+1)%4;p=[last[i],last[j],new[j],new[i]]
    if h==last[0][2]:
     if i%2==0:m.face(p,('soffit',0,.33,.66,1))
    elif name=='wall-high' and h==3.41 and i%2:
     s=1 if i==1 else -1
     m.project(p[:3]+[(p[0][0],-s*.433,h),(p[0][0],s*.433,h)]+p[3:],prefix+'f',(1,2),(-d,-1.005,d,z),span=(.04,0,.04+.64/w,1))
    elif i%2==0:fa(m,p,1-i)
    else:m.project(p,prefix+'b',(1,2),(-d,-1.005,d,z),span=(.04,0,.04+.64/w,1))
  last=new
 m.face(last,('soffit',0,.02,1,.38),Z)
 return m
def bridge():
 m=Form('arch-far')
 outline=[(-3,-1.005),(-1.5,-1.005),(-1.5,2.6),(-1.14,3.43),(0,4.15),(1.14,3.43),(1.5,2.6),(1.5,-1.005),(3,-1.005),(3,4.77),(3.2,5.1),(-3.2,5.1),(-3,4.77)]
 a=[(x,.745 if h<5 else .9,h) for x,h in outline]
 fa(m,a);fa(m,flip(a),-1)
 for i in range(len(a)):
  j=(i+1)%len(a)
  if i in (0,7):continue
  p=[a[i],a[j],flip(a)[j],flip(a)[i]]
  if i in (8,12):m.project(p,'af',(1,2),(-.75,-1.005,.75,5.1),span=(.025,0,.255,1))
  else:m.face(p,('soffit',0,.49,.92,.94) if i<7 else ('soffit',0,.02,1,.37))
 return m
def hall():
 m=Form('front-far')
 # split upper portal on the clock axis. Rectangular returns leave a real passage.
 outer=[(3.5,2.20,.48),(8.74,2.04,.48),(8.74,2.04,5.39),(9.2,2.404,5.99),(8.95,2.2,6.88),(3.5,2.2,6.88),(3.5,2.21,7.89),(3.78,2.599,8.05),(3.24,2.12,8.105),(3.24,2.12,11.18),(3.7,2.54,11.4),(3.57,2.24,13.10),(2.14,2.24,13.10),(2.,2.24,13.32),(0,2.24,13.32)]
 inner=[(2,2.2,.48),(2,2.2,5),(1.655,2.2,5.908),(.817,2.2,6.801),(0,2.2,7.36)]
 for side in [-1,1]:
  a=[(side*x,y,z) for x,y,z in outer];b=[(side*x,y,z) for x,y,z in inner]
  for s in (-1,1):
   r=a if s==1 else flip(a);q=b if s==1 else flip(b)
   fa(m,r[0:6],s)
   fa(m,[r[0]]+r[5:7]+q[::-1],s)
   fa(m,r[6:]+[q[-1]],s)
   for l,u in [(q[0],r[0]),(r[0],r[1])]:
    fa(m,[l,u,(u[0],u[1],-1.005),(l[0],l[1],-1.005)],s)
  low=(side*8.74,2.04,-1.005)
  for u,v in [(low,a[1])]+list(zip(a[1:],a[2:])):
   p=[u,v,flip([v])[0],flip([u])[0]]
   if abs(u[0])>8 and abs(v[2]-u[2])>.01:m.project(p,'side',(1,2),(-2.6,-1.005,2.6,6.88))
   elif abs(v[2]-u[2])<.3:m.face(p,('soffit',0,.02,1,.37))
   elif u[2]>=11.3:m.face(p,('side',.12,.31,.87,.71))
   elif u[2]>=8:m.project(p,'fb',(1,2),(-2.6,-1.005,2.6,13.32),span=(.366,0,.634,1))
   else:m.face(p,('side',.14,.43,.87,.665))
  m.sew(b,flip(b),lambda i:('soffit',0,.49,1,1))
 # tunnel floor and threshold
 m.face([(-2,2.2,.48),(2,2.2,.48),(2,-2.2,.48),(-2,-2.2,.48)],('side',.15,.423,.85,.69),Z)
 fa(m,[(-2,-2.2,.48),(2,-2.2,.48),(2,-2.2,-1.005),(-2,-2.2,-1.005)],-1)
 # steps form an open-bottom extension of the same skin
 prev=[(-2,2.2,.48),(2,2.2,.48)]
 for i,(w,d,z) in enumerate([(2.22,3,.48),(2.6,3.48,.18),(3,4,-.12),(3,4,-.44)]):
  nxt=[(-w,d,z),(w,d,z)]
  p=prev+nxt[::-1]
  if i==0:m.face(p,('side',.13,.575,.84,.642),Z)
  else:fa(m,p)
  if i!=3:
   for j in [0,1]:
    q,r=prev[j],nxt[j]
    m.face([q,r,(*r[:2],-.44),(*q[:2],-1.005 if i==0 else -.44)],('side',.1,.33,.42,.43))
  prev=nxt
 return m
def build(name):
 return hall() if name=='front' else bridge() if name=='arch' else shallow_wall(name)
