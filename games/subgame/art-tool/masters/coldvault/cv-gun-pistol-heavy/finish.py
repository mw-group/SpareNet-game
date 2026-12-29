import sys,os,subprocess,json,math,numpy as np,time
from PIL import Image
from math import pi
W=4096
parts=json.load(open('tmp/parts.json'))
def raster():
 data=np.load('tmp/lo.npz')
 hit=np.zeros((W,W),bool)
 stream=open('tmp/surf','wb');dest=open('tmp/dest','wb')
 tot=0
 for i,(name,mat,bone,N,H) in enumerate(parts):
  v,f,n,uv,tan=(data[str(i)+k] for k in 'vfnut')
  channels=np.concatenate((v[f],n,tan),axis=2).astype('f')
  clash=0
  for a,b in zip(uv*W-.5,channels):
   l,t=np.ceil(a.min(0)).astype(int);r,h=np.floor(a.max(0)).astype(int)+1
   if r<=l or h<=t:continue
   y,x=np.ogrid[t:h,l:r];u=x-a[0,0];v=y-a[0,1]
   (q,w),(e,z)=a[1:]-a[0];den=q*z-w*e
   if abs(den)<1e-8:continue
   S=(u*z-v*e)/den;T=(q*v-w*u)/den
   j,k=np.where((S>=0)&(T>=0)&(S+T<=1))
   if len(j)==0:continue
   clash+=hit[j+t,k+l].sum()
   hit[j+t,k+l]=True;tot+=len(j)
   val=b[0]+(b[1]-b[0])*S[j,k,None]+(b[2]-b[0])*T[j,k,None]
   buf=np.full((len(j),11),i,'f');buf[:,:10]=val
   stream.write(buf.tobytes());dest.write(((j+t)*W+l+k).astype('i').tobytes())
  print(name,clash,'overlaps',flush=True)
 stream.close();dest.close();print(tot,flush=True)
 open('tmp/count','w').write(' '.join(str(p[-1]) for p in parts))
 from cleanbuild import compile_baker
 compile_baker()
 subprocess.run(['tmp/cast'],check=True)
 print('rays done',flush=True)
if 'bake' in sys.argv:raster()
from PIL import ImageFilter
def sat(x):return np.clip(x,0,1)
def fade(x,a=0,b=1):return sat((x-a)/(b-a))
def inside(sd,soft=.15):return sat(.5-sd/soft)
def box(x,y,w,h,r=.1):
 u=np.abs(x)-w+r;v=np.abs(y)-h+r
 return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)-r
def blur(f,r):return np.asarray(Image.fromarray(np.uint8(sat(f)*255)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def paint():
 pixels=np.fromfile('tmp/dest','i')
 p=np.memmap('tmp/surf','f','r').reshape(-1,11)
 light=np.memmap('tmp/light','f','r').reshape(-1,7)
 print('pixels',len(pixels),len(light),flush=True)
 assert len(light)==len(p)
 valid=np.zeros(W*W,bool);valid[pixels]=True
 def field(x,init=0):
  f=np.full(W*W,init,'f');f[pixels]=x;return f
 # surface bend, sampled in the two tangent directions
 bend=np.zeros(W*W,'f')
 indices=np.full(W*W,-1,'i');indices[pixels]=np.arange(len(p))
 for off in (1,W):
  for j in range(0,len(pixels),300000):
   a=pixels[j:j+300000];a=a[valid[a+off]];b=a+off
   x=indices[a];y=indices[b];delta=p[y,:3]-p[x,:3]
   change=light[y,3:6]-light[x,3:6]
   k=(delta*change).sum(1)/(np.linalg.norm(delta,axis=1)+.0001)
   bend[a]+=k;bend[b]+=k
 bend=bend.reshape(W,W)
 rim=blur(bend*1.7,1.25)*.67+blur(bend*2.5,5)*.5+blur(bend*3,15)*.3
 dirt=blur(-bend*1.6,1.8)+blur(-bend*2.2,5)*.5
 occ=field(light[:,6]).reshape(W,W)
 ao=blur(occ,1.35)/np.maximum(.01,blur(valid.reshape(W,W),1.35))
 # paint in object coordinates. Use images at original spatial frequency.
 scans=[]
 for name in ('stock','patina'):
  m=np.asarray(Image.open(name+'.png').convert('RGB'),np.float32);a=len(m)//2
  for j in range(2):
   for i in range(2):scans.append(m[j*a+12:(j+1)*a-12,i*a+12:(i+1)*a-12])
 def sample(id,u,v):
  a=scans[id];s=len(a)
  xx=(u.astype('i')%(2*s));yy=(v.astype('i')%(2*s))
  return a[np.minimum(yy,2*s-1-yy),np.minimum(xx,2*s-1-xx)]
 rng=np.random.default_rng(126)
 rgb=np.zeros((W*W,3),'uint8');orm=rgb.copy();norm=rgb.copy()
 H=np.zeros(W*W,'f') 
 cut=[0]+list(np.where(np.diff(p[:,-1]))[0]+1)+[len(p)]
 for i,(_,m,*_) in enumerate(parts):
  for j in range(cut[i],cut[i+1],400000):
   s=slice(j,min(cut[i+1],j+400000));a=pixels[s]
   x,y,z=p[s,:3].T;y=y+210;d=94-z;nx,ny,nz=p[s,3:6].T
   wear=rim.ravel()[a]; pit=dirt.ravel()[a];o=sat(ao.ravel()[a])
   u=(y*8.17+x*4.7+50)+i*221;v=(d*8.05+x*6.23+y*.16)+155*i
   gr=sample(0,u,v)[:,0]-195
   ox=sample(1,u+162,v-50)[:,0]-172
   sr=sample(4,u+251,v-201)[:,1]-135
   spot=sample(5,u+11,v-141)[:,0]-170
   gn=rng.normal(0,1,len(x)).astype('f')
   # Micro pitting, machining runs and partial oil prints
   steel=m in ('frame','silver','slide','satin')
   col=np.tile(np.array({'frame':[162,164,163],'slide':[189,191,190],'satin':[120,116,105],'silver':[181,182,179],'mag':[76,80,81],'panel':[57,48,42],'foot':[45,46,44]}.get(m,[56,60,63]),'f'),(len(a),1))
   h=np.zeros(len(x),'f')
   met=np.full(len(x),.87 if steel else .73,'f')
   rough=np.full(len(x),.39 if steel else .5,'f')
   def tint(mask,c,height=0,mt=None,r=None):
    nonlocal h,rough,met,col
    w=sat(mask).astype('f');col+=(c-col)*w[:,None];h+=w*height
    if mt is not None:met+=(mt-met)*w
    if r is not None:rough+=(r-rough)*w
   def pin(px,py,r,spin=.3,slot=True):
    u=y-px;v=d-py;dist=np.hypot(u,v)
    tint(inside(dist-r-.66),[33,33,31],-.22)
    tint(inside(dist-r-.36),[146,132,107],.06)
    tint(inside(dist-r),[68,70,69],.19)
    tint(inside(dist-r+.47),[99,98,93],.05)
    if slot:tint(inside(box(u*math.cos(spin)-v*math.sin(spin),u*math.sin(spin)+v*math.cos(spin),r*.86,.48,.17)),[26,25,23],-.24)
   if steel:
    col+=(.31*gr+.18*sr+.17*ox+.09*spot)[:,None]
    rough+=.028+.0014*sr-.0011*gr
   else:
    sc=sample(2,u-171,v+131)[:,0]-46
    col+=np.maximum(sc*.46,-9)[:,None];h+=np.minimum(0,-sc*.00035)
   if m=='silver':
    tint(fade(21-y+ox*.055,0,22)*.36,[89,80,68],-.01,.7,.59)
    tint(fade(d,33,34.3)*fade(y,1,1.5),[65,68,69])
    recess=fade(12.5,0,1)*fade(np.abs(x),13.1,11.85)*inside(box(y-79,d-23.35,38.6,5.9,3))*fade(abs(nx),.5,.95)
    tint(recess,[113,117,115],-.05)
    tint(recess*inside(box(y-79,d-23.45,34.7,3.25,2)),[136,139,135],.04)
    tint(inside(box(y-21,d-23.5,19,6.35,.7))*fade(abs(x),12,10.85),[46,47,46])
    rad=np.hypot(x,d-22)
    tint(inside(rad-10.1)*inside(y-2.3),[91,91,87])
    tint(inside(rad-8.96)*inside(y-2.3),[122,120,111])
    tint((rad<7.6)*(y>1.64)*(y<85.2)*1.,[26,23,22],-.03)
    tint(inside(np.hypot(x,d-35.3)-3.3)*inside(y-2.4),[49,49,48])
    tint(inside(abs(x)-4.7)*inside(d-6.8)*inside(y-122),[121,120,115],-.06)
    h+=.016*np.sin(x*9)*inside(d-7)
    for g in range(5):tint(inside(abs(y-32.5-17*g)-2.7)*inside(d-9),[66,64,60])
   if m=='frame':
    side=fade(abs(x),11.9,12.8)
    tint(inside(np.abs(y-55.5)-42)*side*inside(abs(d-44)-1.35,.45),[110,113,111],-.18)
    tint(inside(abs(d-40.5)-.48)*side,[70,69,64],-.15)
    tint(inside(box(y-136,d-45.5,9.5,2.1,2))*side,[112,113,109],-.16)
    for py,pd,r in ((203,45,2.85),(226,45,1.75),(116,45,2.4),(152,45,3.6)):pin(py,pd,r,.45,False)
    # front and back strap ribs
    mask=fade(d,79,85)*fade(d,145,141)*fade(abs(x),11.5,10.6)*fade(abs(ny),.6,.93)
    tint(mask*(.57+.43*np.cos(4*x)),[65,64,60],-.105)
   if m=='slide':
    # serration valleys, witness paint & rear firing-pin surround
    tint(fade(abs(x),15.8,14.6)*inside(box(y-192.5,d-22.2,23.1,8.4,2))*fade(abs(x),12.8,14.1),[82,84,83])
    tint(fade(d,33.4,34.5),[101,103,103])
    tint(inside(abs(d-36.2)-.44)*fade(abs(nx),.7,.9),[50,50,51],-.13)
    tint(inside(box(x,d-27,7,13,4))*fade(y,231,232),[57,61,62])
    tint(inside(np.hypot(y-227.7,d-19.3)-2.12),[64,61,56],-.11)
    tint(inside(np.hypot(y-227.7,d-19.3)-1.54),[193,52,22],.075,.12,.36)
    tint(inside(box(y-144,d-23,14,1.8,1.6))*fade(-x,15,16),[120,122,121],-.17)
    tint(inside(box(x,y-189,5.45,24.5,3))*inside(d-7),[101,102,100],-.09)
    h+=.036*np.cos(x*6.5)*inside(d-7)*inside(abs(x)-5.1)
    tint(inside(box(x,y-191.25,5.9,22.38,4.5))*fade(d,7,7.8)*inside(d-8.2),[71,73,73],-.09)
    tint(inside(box(x,y-191.25,4.85,21.2,4))*fade(d,7,7.8)*inside(d-8.2)*(.63+.37*np.cos(x*5.8)),[125,124,119],.06)
    pin(232,35.9,1.16,0,False)
    tint(fade(y,240,240.8)*inside(abs(x)-13)*(.5+.5*np.cos(5*d)),[83,84,82],-.048)
   if m=='piston':
    tint((.5+.5*np.cos((y-127)*1.5))**3,[121,115,103],.11)
   if m=='satin':
    tint(inside(np.hypot(x,d-16.7)-5.7)*fade(y,146,147),[24,24,23],-.03)
    tint(inside(box(y-144,d-17.5,14,2,1.4))*fade(x,12,14),[60,59,53],-.18)
    tint(inside(box(y-144,d-17.5,13.2,1.26,1))*fade(x,12,14),[98,95,84],.065)
   if m=='panel':
    # phenolic flange, contrasting rubber wrap and two checkering densities
    base=sample(6,u,v)
    col=base*.64+[13,11,10];met*=0;rough[:]=.47
    du=(y-211.1-.297*(d-101))
    bound=box(du,d-101,17.9,40.8,5.4)
    tint(inside(bound-.8),[32,25,21],-.13)
    tint(inside(bound),[119,80,50],.1)
    rubber=.47*sample(3,u,v)+.38*sample(7,u,v)+[4,4,4]
    tint(inside(bound+.69),rubber,.07,.02,.62)
    border=box(du,d-101,14.55,36.9,4.2)
    tint(inside(border-.87)*inside(-border),[24,22,20],-.09)
    k=np.abs(np.mod((du*.87+(d-101)*.65)*.52,1)-.5)
    l=np.abs(np.mod((du*.87-(d-101)*.65)*.52,1)-.5)
    checks=1-2*np.maximum(k,l)
    mask=inside(border+.44)
    tint(mask,[30,29,28],-.04)
    col+=(mask*checks*39)[:,None]
    relief=mask*checks*fade(np.abs(du)*1.05+abs(d-101)*.56,7.2,7.6)
    for dd,yy in [(72,202.4),(131.5,220.15)]:
     relief*=fade(np.hypot(d-dd,y-yy),6.7,7.15)
    h+=relief*.32
    for dd,yy in [(72,202.4),(131.5,220.15)]:
     tint(inside(np.hypot(d-dd,y-yy)-6.7),[53,48,43],.05)
     tint(inside(np.hypot(d-dd,y-yy)-5.57),[126,89,57],-.04,.54)
     pin(yy,dd,4,dd*.22)
     met+=.74*inside(np.hypot(d-dd,y-yy)-4.8)
    emblem=np.abs(du)*1.05+abs(d-101)*.56
    tint(inside(emblem-7.2),[20,20,18],-.14)
    tint(inside(emblem-6.5),[142,107,70],.08,.42)
    tint(inside(emblem-5.7),[47,43,39],.06,.08)
    for k in [-1,0,1]:tint(inside(box(du-k*1.8,d-101,.48,5.2-abs(k)*2,.28)),[144,119,86],.05,.45)
   if m=='foot':
    met*=.25;rough+=.1
    tint(inside(abs(d-153.9)-.7),[18,19,18],-.21)
    tint(inside(box(x,y-226,10.8,21,5))*fade(d,158,159),[30,31,28],-.18)
   if m=='mag':
    tint(inside(box(y-198-.29*(d-60),d-98,11,43,5)),[53,56,57],-.12)
    for b in range(7):
     dx=y-198-.29*(d-60)-6;dist=np.hypot(dx,d-60-12*b)
     tint(inside(dist-2),[143,132,109],-.1)
     tint(inside(dist-1.52),[23,23,21],-.13)
   if m=='lever':
    pin(219,26.2,3.8,.56)
    tint(inside(box(y-232.3,d-28.4-.105*(y-232.3),6.0,2.1,1.3))*(.5+.5*np.cos(y*4.5)),[21,22,23],-.135)
   if m=='catch':
    pin(151.7,45,3.26,.7,False)
    tint(inside(box(y-181,d-45.2,9.5,2.35,.6))*(.5+.5*np.cos(d*4.6)),[20,20,21],-.17)
   if m=='release':tint(inside(np.hypot(y-174,d-57)-3.42)*(.5+.5*np.cos((y+d)*5)),[20,20,21],-.11)
   if m=='hammer':
    tint(inside(np.hypot(y-254.2,d-19.3)-5.06),[27,27,25],-.08)
    tint(fade(y,257,260)*(.5+.5*np.cos(4*d)),[23,23,24],-.14)
   if m in ['rear','sight']:
    tint(fade(ny,.7,.94)*(.5+.5*np.cos(7*d)),[33,34,35],-.06)
    r=np.hypot(abs(x)-7.7,d-2.05) if m=='rear' else np.hypot(x,d-1.45)
    tint(fade(ny,.7,.93)*inside(r-2.08),[16,18,18],-.16)
    tint(fade(ny,.7,.93)*inside(r-1.5),[247,226,156] if m=='rear' else [255,92,20],.13,0,.39)
   # worn metal, compacted dust in the fillets, scratches and variation
   col+=((spot*.097+ox*.084+sr*.075)+gn*3.5)[:,None]
   if steel or m in ('lever','hammer','rear','catch','foot','mag'):
    cuts=sample(2,u+413,v-137)[:,0]
    scratch=fade(cuts,82,202)*sat(.55+wear+.18*np.sin(.048*y+.041*d)+.22*np.cos(.13*y-.19*d))
    tint(scratch*.88,[237,225,207],-.080,.92,.33)
    if steel:
     # longitudinal grind marks and dried oil against exposed screw edges
     col+=((np.sin(d*15.8+x*12.8)+np.sin(d*10.9-x*12.6))*(1.7+.45*gn))[:,None]
     rough+=.028*np.sin(d*12.3+x*15.4)
     tint(fade(-sr,15,58)*.22,[134,107,78],-.008,.61,.51)
   pat=fade(-ox,16,90)
   tint(pat*.29,[100,68,43],-.026)
   metallic=1 if m not in ('foot','panel') else .19
   rub=wear*sat(.93+.008*sr+.008*gr+.012*ox+.09*gn)*metallic
   tint(rub*.89,[230,224,208],-.012,.93,.285)
   col*=((.40+.60*o)*(1-.41*sat(pit)))[:,None]
   tint(sat(pit+.35*(1-o))*(.18+.13*pat),[79,57,40],.011,.05,.73)
   rough+=gn*.017+ox*.0014+spot*.0013+pat*.057+.1*(1-o)
   h+=.0047*gn+.0003*gr+.00019*spot
   rgb[a]=np.clip(col,6,250).astype('B')
   orm[a]=(np.stack((o,np.clip(rough,.21,.84),sat(met)),1)*255).astype('B')
   H[a]=h
 # tangent normal from high plus fine relief
 for j in range(0,len(pixels),300000):
  s=slice(j,min(j+300000,len(pixels)));a=pixels[s]
  base=light[s,:3].copy()
  for k,off in enumerate([1,W]):
   dh=(H[a+off]-H[a-off])*valid[a-off]*valid[a+off]
   base[:,k]-=dh*3.2
  base/=np.maximum(.0001,np.linalg.norm(base,axis=1,keepdims=True));norm[a]=np.clip(127.5+127.5*base,0,255).astype('B')
 # UV bleed, preserving every painted texel
 valid=valid.reshape(W,W)
 A=np.concatenate([rgb,orm,norm],1).reshape(W,W,9)
 A[~valid]=[77,77,76,255,129,0,128,128,255]
 for step in range(9):
  for ax in (0,1):
   old=valid.copy()
   for off in (1,-1):
    jj,kk=np.nonzero(np.roll(old,off,axis=ax)&~valid)
    A[jj,kk]=A[(jj-off*(ax==0))%W,(kk-off*(ax==1))%W]
    valid[jj,kk]=True
 for i,name in enumerate(('color','orm','normal')):
  image=Image.fromarray(A[::-1,:,3*i:3*i+3])
  image.save('tmp/'+name+'.jpg',quality=95,subsampling=0)
  print(name,flush=True)
if 'rays' not in sys.argv:paint()
