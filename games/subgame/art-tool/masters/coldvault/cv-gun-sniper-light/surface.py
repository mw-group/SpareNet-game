"""Bake material layers in part space. Texture coordinates run bottom up here."""
from PIL import Image
import numpy as np,pickle
from math import pi
N=4096
data=pickle.load(open('tmp/vm.pkl','rb'))
a=np.memmap('tmp/bake.f32','f',mode='r',shape=(N,N,12))
def sat(x):return np.clip(x,0,1)
def line(x,w,f=.23):return sat((w+f-np.abs(x))/f)
def pulse(x,f,w):return line((x+f*.5)%f-f*.5,w)
def gaussian(x,s):return np.exp(-(x/s)**2)
def panel(x,y,w,h,r):
 a=np.abs(x)-w+r;b=np.abs(y)-h+r
 return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(0,a),np.maximum(0,b))-r
def mix(x,y,t):return x+(y-x)*t[...,None]
def box(x,n):
 z=np.pad(x,((n,n),(n,n)),mode='edge')
 z=np.cumsum(np.cumsum(z,dtype=np.float64,axis=0),axis=1)
 s=2*n
 return np.float32((z[s:,s:]-z[:-s,s:]-z[s:,:-s]+z[:-s,:-s])/(s*s))
def smear(t,n):return box(t*mask,n)/np.maximum(.01,box(mask,n))
tiles=[]
for fname in ['paint1.png','paint2.png']:
 tex=np.float32(Image.open(fname).convert('RGB'))
 m=len(tex)//2
 for i in range(4):
  b=tex[(i//2)*m+12:(1+i//2)*m-12,(i%2)*m+12:(1+i%2)*m-12]
  tiles.append(b-b.mean((0,1)))
def grain(idx,u,v):
 t=tiles[idx];dim=len(t)-1
 I=np.int32(dim-np.abs(u%(dim*2)-dim));J=np.int32(dim-np.abs(v%(dim*2)-dim))
 return t[J,I]
# RGB, roughness and metallic in byte space, reference material index
palette={
 'sage':(108,115,91,156,32,0),'pad':(49,48,45,203,0,3),'hide':(130,70,41,142,0,2),
 'grip':(51,48,43,179,0,3),'mag':(66,72,74,120,158,1),'blue':(57,65,73,114,164,1),
 'carrier':(146,148,143,95,204,1),'steel':(146,148,143,95,204,1),'pin':(65,68,67,109,188,1),'knob':(55,54,49,142,93,3),
 'barrel':(58,64,72,108,180,1),'crown':(68,73,77,126,176,1),
 'scope':(53,60,68,108,150,1),'mount':(66,73,77,128,144,1),'cup':(41,39,40,183,0,3),
 'focus':(44,48,51,149,69,3),'gold':(186,132,62,106,183,1),'hood':(49,56,62,129,131,1),
 'dial':(57,63,65,111,157,1),'stop':(143,47,28,124,34,0),'glass':(17,42,56,33,92,1)}
mask=np.float32(a[:,:,10]>0)
ao=smear(a[:,:,8],3)*.62+smear(a[:,:,8],8)*.38
cv=smear(a[:,:,9],3)
edge=smear(np.maximum(0,a[:,:,9]),7)
color=np.zeros((N,N,3),'u1');orm=color.copy();norm=color.copy();height=np.zeros_like(mask)
rng=np.random.default_rng(918)
print('UV coverage',mask.mean(),flush=True)
for start in range(0,N,256):
 block=a[start:start+256]
 for i,p in enumerate(data):
  sy,sx=np.nonzero(block[:,:,10]==i+1)
  if not len(sx):continue
  k=sy+start,sx
  x,y,z,nx,ny,nz,tu,tv,o,c,idx,disp=a[k].T
  mat=p['mat'];R,G,B,r0,m0,g=palette[mat]
  u=(y+.61*x+.27*z)*6;v=(z-.78*x+.21*y)*6
  # octaves in continuous object space
  f=grain(g,u+179*i,v+143*i)*.74+grain(g+4,u*.69+361,v*.81-51)*.55
  small=grain(1,u*1.37-162,v*1.03+125)
  cloud=grain(4,u*.31+87,v*.31-71)
  speck=np.float32(rng.normal(0,1,len(x)))
  mottled=(cloud[:,0]+cloud[:,1])*.5
  noise=f.mean(1)+speck*2
  patina=grain(1,u*.47+36,v*.52)[:,0]
  rgb=np.float32([R,G,B])+f*.69+(speck*2.7+mottled*.44+small[:,0]*.22)[:,None]
  oc=sat((ao[k]*.75+o*.25-.035)*1.24)
  cur=c*.44+cv[k]*.56
  scuff=sat((edge[k]-.05)*2.6+np.maximum(0,cur-.12)*1.2)
  wear=sat(scuff*(.82+noise*.057+patina*.048+speck*.15)-.13)
  metal=m0+noise*.18;rough=r0-noise*.97+patina*.73+speck*6
  h=noise*(.0025 if g==1 else .004)+speck*.006
  if mat=='sage':
   # rubbed ferrules, small islands of exposed aluminium
   chips=sat((f[:,0]+noise*.4-25+16*scuff)*.09)
   wear=sat(wear*1.07+chips)
   h-=.065*chips
   rgb+=np.float32([9,4,-3])*sat((patina+7)/13)[:,None]
   # shallow pressed flats and blended rebates
   d=panel(y-106,z-39,24,10,5)
   q=panel(y-72,z-59,70,5.8,4.2)
   side=sat((abs(nx)-.63)*4)
   seam=(line(d,.62)+line(q,.55))*side
   h-=seam*.32;rgb*=1-seam[:,None]*.31
   ribs=pulse(y-z*.35+2,7,1.1)*line(z-39,6)*line(y-105,19)*side
   h-=ribs*.25;rgb*=1-ribs[:,None]*.21
   nick=pulse(y-.5*z,6,1.6)*line(y-213,10)*side
   stripes=(line(y-184,2.3)+line(y-191,.85))*sat((z-50)*.4)
   rgb=mix(rgb,[198,148,72],sat(stripes*(.88+noise*.012+speck*.08)))
   dot=np.hypot(y+4,z-63)
   rgb=mix(rgb,[189,69,40],line(dot,1.85)*side)
   rgb=mix(rgb,[216,193,134],line(dot-6.2,.55)*side*line(z-67,2.7))
  if mat in ('blue','barrel','scope'):
   # receiver side relief, milling marks and engraved witness marks
   if p['name']=='receiver':
    d=panel(y-74,z-90,61,10,8)
    side=sat(-nx*3)
    flutes=side*line(z-90,5.5)*line(y-71,48)*pulse(y-z*.46,6.8,1.35)
    seam=line(d,.75)*side
    h-=seam*.28+flutes*.19
    rgb*=1-(seam*.4+flutes*.28)[:,None]
    ifill=np.hypot(y-145,z-90)
    rgb*=1-(line(ifill-4,.65)*.5+line(ifill,1.8)*.6)[:,None]
    h-=line(ifill,1.8)*.22
   if mat=='barrel':
    relief=line(y-186,1.1)+line(y-191,.8)+line(y-607,2)
    rgb*=1-relief[:,None]*.36;h-=.23*relief
   if mat=='scope':
    theta=np.arctan2(z-139,x)
    seam=line(y+59,.65)+line(y-174,1.1)+line(y-197,.9)+line(y-127,.5)
    rgb*=1-.36*seam[:,None];h-=.22*seam
    tic=pulse(theta*16,4.19,.22)*line(y+52,2.3)
    rgb=mix(rgb,[215,197,150],tic*.84)
  if mat=='carrier':
   # Hardened rear shroud, polished bolt body, lock and witness
   shroud=sat((y+39)*3)*sat((-23-y)*3)
   rgb=mix(rgb,np.float32([51,61,70])+f*.72,shroud)
   edges=line(y+48,.55)+line(y+27,.65)+line(y+35,.65)+line(y-121,.65)+line(y-125,.65)
   rgb*=1-edges[:,None]*.4
   h-=.19*edges
   slot=pulse(np.arctan2(z-90,x)*11.7,12.25,1.15)*line(y-74,34)
   rgb*=1-slot[:,None]*.24
   h-=slot*.16
   stop=sat((-51.4-y)*3)
   ring=np.hypot(x,z-90)
   indicator=mix(np.float32([48,55,62])+f*.7,[164,58,32],sat((5-ring)*1.8))
   indicator=mix(indicator,[185,137,78],line(ring-6.6,.52))
   rgb=mix(rgb,indicator,stop)
   h-=.25*line(ring-4.8,.43)*stop
  if mat=='hide':
   # saddle seam with light waxed thread
   side=sat((abs(x)-14)*.45)
   d=panel(y+208,z-84,49,12,8)
   seam=line(d,1.25)*side
   stitch=seam*line(d,.33)*pulse(y+.64*z,3.85,1.14)
   rgb*=1-.47*seam[:,None]
   rgb=mix(rgb,[218,161,94],stitch*.9);h+=.29*stitch-.16*seam
   h+=noise*.0025
  if mat in ('pad','grip','knob'):
   if mat=='grip':
    d=panel(y-.21*z+2,z+20,14,34,7)
    border=line(d,1.1)*sat((abs(x)-11)*.5)
    diamond=(pulse(y+z,4,.45)+pulse(y-z,4,.45))*.5*sat(-d)
    h+=.21*diamond-.18*border
    rgb*=(1-.37*border+.21*diamond)[:,None]
   elif mat=='pad':
    tread=pulse(z+.035*y,10,1.7)
    h-=tread*.57;rgb*=1-tread[:,None]*.48
   else:
    check=pulse(2*z+x,3,.38)*.45+pulse(2*x-z,3,.38)*.45
    h+=.18*check;rgb+=check[:,None]*13
  if mat=='mag':
   upper=sat((z-18)*.7)
   rgb*=1-.3*sat((-30-z)*2)[:,None]
   rgb*=1-.31*upper[:,None]
   lip=sat((z-40)*2)*line(x,7)*line(y-112,28)
   h-=lip*.58;rgb*=1-.79*lip[:,None]
   insert=lip*line(x-1,4)*line(y-112,23)
   rgb=mix(rgb,[96,86,60],insert*.8)
   h+=insert*.35
   d=panel((y+z*.06+10)%20-10,z+5,4.3,21,3.8)
   side=sat((abs(x)-12)*.65)*line(y-111,26)
   h-=side*sat(-d*.69)*.9
   rgb*=1-(sat(-d)*.33+line(d,.78)*.27)[:,None]*side[:,None]
   rgb=mix(rgb,[170,126,67],line(z+23,1.5)*sat(.82+speck*.18))
  if mat=='cup':
   h*=.37;rgb*=.88
  if mat=='pin':
   rgb*=1-sat(oc*2)[:,None]*.48
  if mat=='dial':
   u,v,w=(x,y-49,z-139) if i==28 else (y-49,z-139,abs(x))
   ph=np.arctan2(v,u)
   ring=np.hypot(u,v)
   ticks=pulse(ph*13,2*pi*13/40,.31)*line(w-18,1.6)
   end=33*(.85 if i==30 else 1.)
   ticks+=pulse(ph*13,2*pi*13/32,.34)*line(ring-11,1.6)*sat(w-end+2)
   rgb=mix(rgb,[215,194,144],sat(ticks*.87))
   rgb=mix(rgb,[203,133,52],line(u,.87)*line(v-8,5)*sat(w-end+2))
   groove=line(v,1)*line(u,5)*sat(w-end+2)
   rgb*=1-groove[:,None]*.78;h-=groove*.65
  if mat=='glass':
   r=np.hypot(x,z-139)/(17 if i==31 else 20)
   rgb=np.float32([11,24,39])+np.float32([18,52,53])*gaussian(r-.76,.33)[:,None]
   rgb+=np.float32([65,89,94])*gaussian(z-147+.43*x,3)[:,None]*sat(1-r)[:,None]
   rgb+=np.float32([64,32,10])*gaussian(r-.87,.043)[:,None]
   rgb+=np.float32([92,128,132])*gaussian(np.hypot(x+8,z-146),2.1)[:,None]
   oc*=.29;h*=.012;wear*=0;rough=28+speck*1.2
  if g in (0,1) and mat!='glass':
   rgb=mix(rgb,[181,174,155] if mat=='sage' else [154,155,150],wear*.89)
   metal+=wear*(200-m0);rough-=wear*38
   h-=wear*.042
  else:rgb+=wear[:,None]*31
  dust=sat(oc*.38+.003*mottled+.005*patina-.034)
  rgb=mix(rgb,[139,111,84],dust)
  rgb*=np.maximum(.21,1-.83*oc+.16*cur+.089*scuff)[:,None]
  color[k]=np.clip(rgb,4,246)
  orm[k]=np.clip(np.stack([255*(1-.89*oc),rough+oc*43,metal-oc*18],axis=-1),0,255)
  height[k]=h
 print('paint',start,flush=True) if start%1024==0 else None
for start in range(0,N,256):
 k=slice(start,start+256)
 def grad(axis):
  f=np.roll(height,-1,axis)[k];b=np.roll(height,1,axis)[k]
  return (f-b)*np.roll(mask,-1,axis)[k]*np.roll(mask,1,axis)[k]*2.2
 x=a[k][:,:,6];y=a[k][:,:,7]
 z=np.sqrt(np.maximum(.001,1-x*x-y*y))
 x=x-grad(1);y=y-grad(0)
 m=127.5/np.sqrt(x*x+y*y+z*z)
 norm[k]=np.clip(np.stack([127.5+x*m,127.5+y*m,127.5+z*m],axis=-1)+.5,0,255)
# propagate actual border texels across eight or more pixels on every island
valid=mask.astype(bool)
for i in range(10):
 for axis in [0,1]:
  for d in [-1,1]:
   ext=np.roll(valid,d,axis)&~valid
   y,x=np.where(ext)
   source=((y-d*(axis==0))%N,(x-d*(axis==1))%N)
   for im in (color,orm,norm):im[y,x]=im[source]
   valid[y,x]=True
for name,im,fill in [('color',color,[58,61,60]),('orm',orm,[255,134,57]),('normal',norm,[128,128,255])]:
 im[~valid]=fill
 Image.fromarray(im[::-1]).save('tmp/'+name+'.jpg',quality=95,subsampling=0)
